
"""
DAY 18 - SCENARIO PLANNER API TESTS

Tests hypothetical research scenarios only.
No PostgreSQL writes.
"""

import os
import unittest

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


TOKENS = {
    "CARBON_FARMER_TOKEN": "f" * 40,
    "CARBON_OFFICER_TOKEN": "o" * 40,
    "CARBON_ADMIN_TOKEN": "a" * 40,
    "CARBON_AUDITOR_TOKEN": "u" * 40,
}


class TestScenarioPlannerAPI(unittest.TestCase):

    def setUp(self):

        env = patch.dict(
            os.environ,
            TOKENS,
        )

        env.start()
        self.addCleanup(env.stop)

        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def headers(self, role="officer"):

        return {
            "Authorization": (
                "Bearer "
                + TOKENS[
                    "CARBON_"
                    + role.upper()
                    + "_TOKEN"
                ]
            )
        }

    def payload(
        self,
        district="Colombo",
        species="Teak",
        number_of_trees=10,
    ):

        return {
            "district": district,
            "species": species,
            "number_of_trees": number_of_trees,
        }

    # --------------------------------------
    # TEST 1: Authentication
    # --------------------------------------

    def test_authentication_required(self):

        response = self.client.get(
            "/api/scenario-planner/options"
        )

        self.assertEqual(
            response.status_code,
            401,
        )

    # --------------------------------------
    # TEST 2: Farmer access
    # --------------------------------------

    def test_farmer_restricted(self):

        response = self.client.get(
            "/api/scenario-planner/options",
            headers=self.headers("farmer"),
        )

        self.assertEqual(
            response.status_code,
            403,
        )

    # --------------------------------------
    # TEST 3: Available presets
    # --------------------------------------

    def test_options(self):

        response = self.client.get(
            "/api/scenario-planner/options",
            headers=self.headers(),
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertIn(
            "Colombo",
            data["districts"],
        )

        self.assertIn(
            "Teak",
            data["species"],
        )

        self.assertEqual(
            data["projection_years"],
            [1, 5, 10, 20],
        )

    # --------------------------------------
    # TEST 4: Unsupported district
    # --------------------------------------

    def test_unsupported_district(self):

        response = self.client.post(
            "/api/scenario-planner/run",
            headers=self.headers(),
            json=self.payload(
                district="Unsupported District",
            ),
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    # --------------------------------------
    # TEST 5: Unsupported species
    # --------------------------------------

    def test_unsupported_species(self):

        response = self.client.post(
            "/api/scenario-planner/run",
            headers=self.headers(),
            json=self.payload(
                species="Unsupported Species",
            ),
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    # --------------------------------------
    # TEST 6: Invalid tree count
    # --------------------------------------

    def test_invalid_tree_count(self):

        response = self.client.post(
            "/api/scenario-planner/run",
            headers=self.headers(),
            json=self.payload(
                number_of_trees=0,
            ),
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    # --------------------------------------
    # TEST 7: Calculation using model fixture
    # --------------------------------------

    def test_calculation_uses_existing_model(self):

        fake_model_output = {
            "adjusted_co2_change_kg": 12.5,
            "environmental_modifier": 0.85,
            "calibrated": False,
            "scientifically_approved": False,
            "net_removal_calculated": False,
        }

        with patch(
            "app.scenario_planner_api."
            "calculate_site_adjusted_growth",
            return_value=fake_model_output,
        ) as model:

            response = self.client.post(
                "/api/scenario-planner/run",
                headers=self.headers(),
                json=self.payload(
                    number_of_trees=10,
                ),
            )

        self.assertEqual(
            response.status_code,
            200,
        )

        data = response.json()

        self.assertEqual(
            len(data["projections"]),
            4,
        )

        self.assertEqual(
            model.call_count,
            4,
        )

        self.assertEqual(
            data["projections"][0][
                "total_living_stock_change_kgco2"
            ],
            125.0,
        )

        self.assertFalse(
            data["metric"]["is_net_removal"]
        )

        self.assertFalse(
            data["database_modified"]
        )

    # --------------------------------------
    # TEST 8: Actual Day 12 model
    # --------------------------------------

    def test_existing_day12_model_runs(self):

        response = self.client.post(
            "/api/scenario-planner/run",
            headers=self.headers(),
            json=self.payload(
                number_of_trees=5,
            ),
        )

        self.assertEqual(
            response.status_code,
            200,
            msg=response.text,
        )

        data = response.json()

        years = [
            p["years_from_start"]
            for p in data["projections"]
        ]

        self.assertEqual(
            years,
            [1, 5, 10, 20],
        )

        self.assertFalse(
            data["metric"]["is_verified"]
        )

    # --------------------------------------
    # TEST 9: Auditor access
    # --------------------------------------

    def test_auditor_can_run_scenario(self):

        response = self.client.get(
            "/api/scenario-planner/options",
            headers=self.headers("auditor"),
        )

        self.assertEqual(
            response.status_code,
            200,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
