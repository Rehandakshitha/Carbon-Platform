
"""
CARBON PLATFORM - DAY 19
SCENARIO PLANNER SCIENTIFIC CONSISTENCY TESTS

Tests numerical and API consistency.

These tests DO NOT scientifically calibrate
or validate the model against field data.

No database writes are performed by this test.
"""

import os
import secrets
import unittest

from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app


class TestDay19ScenarioScience(unittest.TestCase):

    def setUp(self):

        tokens = {
            f"CARBON_{role}_TOKEN":
                secrets.token_urlsafe(40)
            for role in (
                "FARMER",
                "OFFICER",
                "ADMIN",
                "AUDITOR",
            )
        }

        self.tokens = tokens

        env_patch = patch.dict(
            os.environ,
            tokens,
        )

        env_patch.start()
        self.addCleanup(env_patch.stop)

        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def request_scenario(
        self,
        count=1,
        role="OFFICER",
    ):

        headers = {}

        if role is not None:
            headers["Authorization"] = (
                "Bearer "
                + self.tokens[
                    f"CARBON_{role}_TOKEN"
                ]
            )

        return self.client.post(
            "/api/scenario-planner/run",
            json={
                "district": "Anuradhapura",
                "species": "Jackfruit",
                "number_of_trees": count,
            },
            headers=headers,
        )

    def valid_scenario(self, count=1):

        response = self.request_scenario(count)

        self.assertEqual(
            response.status_code,
            200,
            response.text,
        )

        return response.json()

    # --------------------------------------
    # TEST 1: One-tree model execution
    # --------------------------------------

    def test_one_tree_scenario(self):

        data = self.valid_scenario(1)

        self.assertEqual(
            data["number_of_trees"], 1
        )

        self.assertEqual(
            data["status"], "ok"
        )

    # --------------------------------------
    # TEST 2: All projection horizons
    # --------------------------------------

    def test_projection_horizons(self):

        data = self.valid_scenario(1)

        horizons = [
            p["years_from_start"]
            for p in data["projections"]
        ]

        self.assertEqual(
            horizons,
            [1, 5, 10, 20],
        )

    # --------------------------------------
    # TEST 3: Projection age consistency
    # --------------------------------------

    def test_projection_ages(self):

        data = self.valid_scenario(1)

        for item in data["projections"]:

            self.assertAlmostEqual(
                item["end_age_years"],
                item["start_age_years"]
                + item["years_from_start"],
                places=8,
            )

    # --------------------------------------
    # TEST 4: Tree count scaling
    # --------------------------------------

    def test_tree_count_scaling(self):

        one = self.valid_scenario(1)
        hundred = self.valid_scenario(100)

        for p1, p100 in zip(
            one["projections"],
            hundred["projections"],
        ):

            self.assertEqual(
                p1["years_from_start"],
                p100["years_from_start"],
            )

            expected = (
                p1[
                    "total_living_stock_change_kgco2"
                ] * 100
            )

            actual = p100[
                "total_living_stock_change_kgco2"
            ]

            # Values returned by the API are
            # rounded to four decimal places.
            # A small difference is expected.

            self.assertAlmostEqual(
                actual,
                expected,
                delta=0.0052,
            )

    # --------------------------------------
    # TEST 5: Per-tree calculation consistency
    # --------------------------------------

    def test_per_tree_values_unchanged(self):

        one = self.valid_scenario(1)
        hundred = self.valid_scenario(100)

        for p1, p100 in zip(
            one["projections"],
            hundred["projections"],
        ):

            self.assertEqual(
                p1[
                    "per_tree_living_stock_change_kgco2"
                ],
                p100[
                    "per_tree_living_stock_change_kgco2"
                ],
            )

    # --------------------------------------
    # TEST 6: Positive, increasing example
    # --------------------------------------

    def test_demo_growth_is_nonnegative(self):

        data = self.valid_scenario(1)

        values = [
            item[
                "per_tree_living_stock_change_kgco2"
            ]
            for item in data["projections"]
        ]

        self.assertTrue(
            all(value >= 0 for value in values)
        )

        # This is an expectation for this
        # specific growth demonstration,
        # not a universal rule for all trees.

        self.assertEqual(
            values,
            sorted(values),
        )

    # --------------------------------------
    # TEST 7: Scientific status flags
    # --------------------------------------

    def test_scientific_status(self):

        data = self.valid_scenario(1)

        self.assertEqual(
            data["scenario_type"],
            "hypothetical_research_demonstration",
        )

        self.assertEqual(
            data["model"]["parameters_provenance"],
            "SYNTHETIC_TEST_ONLY",
        )

        metric = data["metric"]

        self.assertFalse(
            metric["is_verified"]
        )

        self.assertFalse(
            metric["is_net_removal"]
        )

        self.assertFalse(
            metric["is_carbon_credit"]
        )

        for item in data["projections"]:

            self.assertFalse(
                item["calibrated"]
            )

            self.assertFalse(
                item["scientifically_approved"]
            )

            self.assertFalse(
                item["net_removal_calculated"]
            )

    # --------------------------------------
    # TEST 8: Scientific warnings
    # --------------------------------------

    def test_scientific_warnings(self):

        data = self.valid_scenario(1)

        warnings = " ".join(
            data["warnings"]
        ).lower()

        self.assertIn(
            "synthetic",
            warnings,
        )

        self.assertIn(
            "not verified net co2 removal",
            warnings,
        )

        self.assertIn(
            "mortality",
            warnings,
        )

    # --------------------------------------
    # TEST 9: Invalid tree counts
    # --------------------------------------

    def test_invalid_tree_counts(self):

        for count in (0, -1, 100001):

            with self.subTest(count=count):

                response = self.request_scenario(
                    count
                )

                self.assertEqual(
                    response.status_code,
                    422,
                )

    # --------------------------------------
    # TEST 10: Access and read-only status
    # --------------------------------------

    def test_access_and_persistence_status(self):

        no_token = self.request_scenario(
            role=None
        )

        self.assertEqual(
            no_token.status_code,
            401,
        )

        farmer = self.request_scenario(
            role="FARMER"
        )

        self.assertEqual(
            farmer.status_code,
            403,
        )

        officer = self.request_scenario(
            role="OFFICER"
        )

        self.assertEqual(
            officer.status_code,
            200,
        )

        self.assertIs(
            officer.json()["database_modified"],
            False,
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
