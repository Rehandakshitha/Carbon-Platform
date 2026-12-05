
"""
CARBON PLATFORM - DAY 19
STEP 4.3: ERROR HANDLING AND RELIABILITY

Tests:
- Malformed JSON
- Missing required values
- Incorrect payload types
- Recovery after invalid requests
- Empty filter results
- Gas filtering
- Pagination
- Database outage handling and recovery
- Repeatable scenario calculations
- Unknown API routes

Requires:
- Running PostgreSQL
- CARBON_DATABASE_URL configured
- Six existing synthetic GHG records

Uses real PostgreSQL only for read requests.
Database outage is simulated using mocking.
No database writes are performed.
"""

import os
import secrets
import unittest

from contextlib import contextmanager
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.advanced_validation import (
    DatabaseCheckUnavailable
)


class TestDay19Reliability(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        if not os.environ.get("CARBON_DATABASE_URL"):
            raise RuntimeError(
                "CARBON_DATABASE_URL must be configured"
            )

    def setUp(self):

        self.tokens = {
            f"CARBON_{role}_TOKEN": secrets.token_urlsafe(40)
            for role in (
                "FARMER",
                "OFFICER",
                "ADMIN",
                "AUDITOR",
            )
        }

        env_patch = patch.dict(
            os.environ,
            self.tokens,
        )

        env_patch.start()
        self.addCleanup(env_patch.stop)

        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def headers(self):

        return {
            "Authorization": (
                "Bearer "
                + self.tokens["CARBON_OFFICER_TOKEN"]
            )
        }

    def scenario(self):

        return {
            "district": "Anuradhapura",
            "species": "Jackfruit",
            "number_of_trees": 10,
        }

    def get_ghg(self, query=""):

        return self.client.get(
            "/api/ghg-observations" + query,
            headers=self.headers(),
        )

    def run_scenario(self, payload=None):

        if payload is None:
            payload = self.scenario()

        return self.client.post(
            "/api/scenario-planner/run",
            json=payload,
            headers=self.headers(),
        )

    # ======================================
    # TEST 1 - MALFORMED JSON
    # ======================================

    def test_malformed_json(self):

        response = self.client.post(
            "/api/scenario-planner/run",
            content="{invalid-json",
            headers={
                **self.headers(),
                "Content-Type": "application/json",
            },
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    # ======================================
    # TEST 2 - MISSING REQUIRED FIELD
    # ======================================

    def test_missing_required_field(self):

        response = self.run_scenario({
            "district": "Anuradhapura",
            "species": "Jackfruit",
        })

        self.assertEqual(
            response.status_code,
            422,
        )

    # ======================================
    # TEST 3 - WRONG PAYLOAD TYPE
    # ======================================

    def test_wrong_payload_type(self):

        response = self.run_scenario([
            "Anuradhapura",
            "Jackfruit",
            10,
        ])

        self.assertEqual(
            response.status_code,
            422,
        )

    # ======================================
    # TEST 4 - RECOVERY AFTER BAD INPUT
    # ======================================

    def test_recovers_after_invalid_request(self):

        bad = self.run_scenario({
            "district": "Anuradhapura",
            "species": "Jackfruit",
            "number_of_trees": -5,
        })

        self.assertEqual(
            bad.status_code,
            422,
        )

        good = self.run_scenario()

        self.assertEqual(
            good.status_code,
            200,
        )

        self.assertEqual(
            good.json()["status"],
            "ok",
        )

    # ======================================
    # TEST 5 - EMPTY GHG FILTER
    # ======================================

    def test_empty_ghg_filter(self):

        response = self.get_ghg(
            "?data_origin=third_party"
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            data["summary"][
                "total_matching_measurements"
            ],
            0,
        )

        self.assertEqual(
            data["observations"],
            [],
        )

    # ======================================
    # TEST 6 - GHG FILTERING
    # ======================================

    def test_ghg_gas_filter(self):

        response = self.get_ghg(
            "?gas=CO2"
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            data["summary"][
                "total_matching_measurements"
            ],
            2,
        )

        self.assertTrue(
            all(
                item["gas"] == "CO2"
                for item in data["observations"]
            )
        )

        units = {
            item["unit"]
            for item in data["observations"]
        }

        self.assertEqual(
            units,
            {"ppm", "umol/m2/s"},
        )

    # ======================================
    # TEST 7 - GHG PAGINATION
    # ======================================

    def test_ghg_pagination(self):

        pages = []

        for offset in (0, 2, 4):

            response = self.get_ghg(
                f"?limit=2&offset={offset}"
            )

            self.assertEqual(
                response.status_code,
                200,
            )

            pages.append(
                response.json()
            )

        ids = []

        for page in pages:

            observations = page["observations"]

            self.assertEqual(
                len(observations),
                2,
            )

            ids.extend(
                item["measurement_id"]
                for item in observations
            )

        self.assertEqual(
            len(ids),
            6,
        )

        self.assertEqual(
            len(set(ids)),
            6,
        )

        self.assertTrue(
            pages[0]["pagination"]["has_more"]
        )

        self.assertTrue(
            pages[1]["pagination"]["has_more"]
        )

        self.assertFalse(
            pages[2]["pagination"]["has_more"]
        )

    # ======================================
    # TEST 8 - TEMPORARY DATABASE FAILURE
    # ======================================

    def test_database_failure_and_recovery(self):

        @contextmanager
        def unavailable_cursor():

            raise DatabaseCheckUnavailable(
                "Simulated temporary database outage"
            )

            yield

        with patch(
            "app.ghg_observations_api.readonly_cursor",
            unavailable_cursor,
        ):

            failed = self.get_ghg()

        self.assertEqual(
            failed.status_code,
            503,
        )

        # The mock is now removed.
        # Check that the actual database works.

        recovered = self.get_ghg()

        self.assertEqual(
            recovered.status_code,
            200,
        )

        self.assertEqual(
            recovered.json()["summary"][
                "total_matching_measurements"
            ],
            6,
        )

    # ======================================
    # TEST 9 - REPEATABLE MODEL OUTPUT
    # ======================================

    def test_repeatable_scenario(self):

        first = self.run_scenario()
        second = self.run_scenario()

        self.assertEqual(
            first.status_code,
            200,
        )

        self.assertEqual(
            second.status_code,
            200,
        )

        self.assertEqual(
            first.json()["projections"],
            second.json()["projections"],
        )

        self.assertFalse(
            first.json()["database_modified"]
        )

        self.assertFalse(
            second.json()["database_modified"]
        )

    # ======================================
    # TEST 10 - UNKNOWN ROUTE
    # ======================================

    def test_unknown_route(self):

        response = self.client.get(
            "/api/nonexistent-day19-route",
            headers=self.headers(),
        )

        self.assertEqual(
            response.status_code,
            404,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
