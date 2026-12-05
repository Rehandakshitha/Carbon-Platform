
"""
DAY 18 - THIRD-PARTY GHG API TESTS

All PostgreSQL results are mocked.
No database modifications.
"""

import os
import unittest

from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch
from uuid import UUID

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


def sample_group():

    return (
        "MOCK_GHG_PROVIDER",
        "synthetic",
        "CO2",
        "concentration",
        "ppm",
        1,
    )


def sample_observation():

    return (
        UUID("00000000-0000-0000-0000-000000000001"),
        "MOCK_GHG_PROVIDER",
        "synthetic",
        "MOCK_SITE_001",
        datetime(
            2026, 11, 18, 8, 0,
            tzinfo=timezone.utc,
        ),
        "CO2",
        "concentration",
        Decimal("420.5"),
        "ppm",
        Decimal("2.5"),
        "synthetic_test_instrument",
        "MOCK_INSTRUMENT",
        "test-v1",
    )


class TestGHGObservationsAPI(unittest.TestCase):

    def setUp(self):

        env = patch.dict(os.environ, TOKENS)

        env.start()
        self.addCleanup(env.stop)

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

    def request_with_cursor(
        self,
        cursor,
        query="",
        role="officer",
    ):

        @contextmanager
        def fake_cursor():
            yield cursor

        with patch(
            "app.ghg_observations_api.readonly_cursor",
            fake_cursor,
        ):

            return self.client.get(
                "/api/ghg-observations" + query,
                headers=self.headers(role),
            )

    def make_cursor(
        self,
        total=1,
        groups=None,
        records=None,
    ):

        cursor = MagicMock()

        cursor.fetchone.return_value = (
            total,
            1 if total else 0,
            1 if total else 0,
        )

        cursor.fetchall.side_effect = [
            [sample_group()] if groups is None else groups,
            [sample_observation()] if records is None else records,
        ]

        return cursor

    # 1. Authentication required

    def test_authentication_required(self):

        response = self.client.get(
            "/api/ghg-observations"
        )

        self.assertEqual(
            response.status_code,
            401,
        )

    # 2. Farmers cannot access

    def test_farmer_restricted(self):

        response = self.client.get(
            "/api/ghg-observations",
            headers=self.headers("farmer"),
        )

        self.assertEqual(
            response.status_code,
            403,
        )

    # 3. Retrieve stored observation

    def test_returns_observation(self):

        cursor = self.make_cursor()

        response = self.request_with_cursor(cursor)

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            data["observations"][0]["value"],
            "420.5",
        )

        self.assertEqual(
            data["observations"][0]["unit"],
            "ppm",
        )

        self.assertTrue(
            data["observations"][0]["is_synthetic"]
        )

    # 4. Empty database

    def test_empty_observations(self):

        cursor = self.make_cursor(
            total=0,
            groups=[],
            records=[],
        )

        response = self.request_with_cursor(cursor)

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            data["summary"]["total_matching_measurements"],
            0,
        )

        self.assertEqual(
            data["observations"],
            [],
        )

    # 5. Gas filters

    def test_parameterized_filters(self):

        cursor = self.make_cursor()

        response = self.request_with_cursor(
            cursor,
            "?gas=CO2&measurement_type=concentration"
            "&data_origin=synthetic",
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        expected = (
            "CO2", "CO2",
            "concentration", "concentration",
            "synthetic", "synthetic",
        )

        self.assertEqual(
            cursor.execute.call_args_list[0].args[1],
            expected,
        )

    # 6. Invalid gas

    def test_invalid_gas(self):

        response = self.client.get(
            "/api/ghg-observations?gas=O3",
            headers=self.headers(),
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    # 7. Pagination limits

    def test_invalid_limit(self):

        response = self.client.get(
            "/api/ghg-observations?limit=500",
            headers=self.headers(),
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    # 8. No invented CO2 comparison

    def test_no_invalid_co2_comparison(self):

        cursor = self.make_cursor()

        response = self.request_with_cursor(cursor)

        comparison = response.json()["comparison"]

        self.assertFalse(
            comparison["direct_tree_co2_comparison_valid"]
        )

        self.assertIsNone(
            comparison["modelled_removal_kgco2e"]
        )

    # 9. Auditor permitted

    def test_auditor_access(self):

        cursor = self.make_cursor(
            total=0,
            groups=[],
            records=[],
        )

        response = self.request_with_cursor(
            cursor,
            role="auditor",
        )

        self.assertEqual(
            response.status_code,
            200,
        )

    # 10. Database failure

    def test_database_unavailable(self):

        @contextmanager
        def broken_cursor():

            raise DatabaseCheckUnavailable(
                "Database unavailable"
            )

            yield

        with patch(
            "app.ghg_observations_api.readonly_cursor",
            broken_cursor,
        ):

            response = self.client.get(
                "/api/ghg-observations",
                headers=self.headers(),
            )

        self.assertEqual(
            response.status_code,
            503,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
