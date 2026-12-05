"""
DAY 18 - DISTRICT SUMMARY API TESTS

All database responses are mocked.
No database records are changed.
"""

import os
import unittest

from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

from app.advanced_validation import (
    DatabaseCheckUnavailable,
)


TOKENS = {
    "CARBON_FARMER_TOKEN": "f" * 40,
    "CARBON_OFFICER_TOKEN": "o" * 40,
    "CARBON_ADMIN_TOKEN": "a" * 40,
    "CARBON_AUDITOR_TOKEN": "u" * 40,
}


class TestDistrictSummaryAPI(unittest.TestCase):

    def setUp(self):

        env_patch = patch.dict(os.environ, TOKENS)
        env_patch.start()
        self.addCleanup(env_patch.stop)

        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def headers(self, role="officer"):

        key = (
            "CARBON_"
            + role.upper()
            + "_TOKEN"
        )

        return {
            "Authorization": (
                "Bearer " + TOKENS[key]
            )
        }

    def request_with_rows(
        self,
        district_rows,
        species_rows,
        role="officer",
    ):

        cursor = MagicMock()

        cursor.fetchall.side_effect = [
            district_rows,
            species_rows,
        ]

        @contextmanager
        def fake_cursor():
            yield cursor

        with patch(
            "app.district_summary_api.readonly_cursor",
            fake_cursor,
        ):

            response = self.client.get(
                "/api/district-summary",
                headers=self.headers(role),
            )

        return response, cursor

    # 1. Authentication

    def test_requires_authentication(self):

        response = self.client.get(
            "/api/district-summary"
        )

        self.assertEqual(
            response.status_code,
            401,
        )

    # 2. Farmer restriction

    def test_farmer_restricted(self):

        response = self.client.get(
            "/api/district-summary",
            headers=self.headers("farmer"),
        )

        self.assertEqual(
            response.status_code,
            403,
        )

    # 3. Empty district

    def test_empty_district(self):

        rows = [
            (
                1, "Ampara", "Eastern",
                0, 0, 0, 0, 0, 0, 0,
            )
        ]

        response, _ = self.request_with_rows(
            rows,
            [],
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        district = response.json()["districts"][0]

        self.assertIsNone(
            district["measurement_coverage_percent"]
        )

        self.assertEqual(
            district["non_demo_registered_trees"],
            0,
        )

    # 4. Demo trees excluded

    def test_demo_trees_separate(self):

        rows = [
            (
                1, "Colombo", "Western",
                1, 1, 5, 0, 0, 0, 0,
            )
        ]

        response, _ = self.request_with_rows(
            rows,
            [],
        )

        data = response.json()

        self.assertEqual(
            data["totals"]["synthetic_demo_trees"],
            5,
        )

        self.assertEqual(
            data["totals"]["non_demo_registered_trees"],
            0,
        )

    # 5. Measurement percentages

    def test_measurement_coverage(self):

        rows = [
            (
                2, "Kandy", "Central",
                2, 3, 0, 4, 3, 2, 1,
            )
        ]

        response, _ = self.request_with_rows(
            rows,
            [],
        )

        district = response.json()["districts"][0]

        self.assertEqual(
            district["measurement_coverage_percent"],
            50.0,
        )

        self.assertEqual(
            district["coordinate_coverage_percent"],
            75.0,
        )

        self.assertEqual(
            district["model_result_availability_percent"],
            25.0,
        )

    # 6. Species mix

    def test_species_mix(self):

        rows = [
            (
                2, "Kandy", "Central",
                1, 1, 0, 4, 4, 2, 0,
            )
        ]

        species = [
            (2, 1, "Coconut", 3),
            (2, 3, "Teak", 1),
        ]

        response, _ = self.request_with_rows(
            rows,
            species,
        )

        mix = response.json()["districts"][0][
            "species_mix"
        ]

        self.assertEqual(len(mix), 2)

        self.assertEqual(
            mix[0]["tree_count"],
            3,
        )

    # 7. CO2 totals not invented

    def test_no_invented_co2_totals(self):

        rows = [
            (
                1, "Colombo", "Western",
                1, 1, 5, 0, 0, 0, 0,
            )
        ]

        response, _ = self.request_with_rows(
            rows,
            [],
        )

        district = response.json()["districts"][0]

        self.assertIsNone(
            district["co2_removal_kgco2e"]
        )

        self.assertEqual(
            district["co2_status"],
            "not_aggregated",
        )

    # 8. Auditor access

    def test_auditor_can_read(self):

        response, _ = self.request_with_rows(
            [],
            [],
            role="auditor",
        )

        self.assertEqual(
            response.status_code,
            200,
        )

    # 9. Database failure

    def test_database_unavailable(self):

        @contextmanager
        def broken_cursor():

            raise DatabaseCheckUnavailable(
                "Database unavailable"
            )

            yield

        with patch(
            "app.district_summary_api.readonly_cursor",
            broken_cursor,
        ):

            response = self.client.get(
                "/api/district-summary",
                headers=self.headers(),
            )

        self.assertEqual(
            response.status_code,
            503,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)