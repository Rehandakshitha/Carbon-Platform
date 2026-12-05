
"""
CARBON PLATFORM - DAY 19
API SECURITY AND INPUT VALIDATION TESTS

Tests:
1. Missing authentication
2. Invalid authentication
3. Farmer role restrictions
4. Officer access
5. Invalid query parameters
6. Scenario output integrity

Uses the existing FastAPI application.
No database modifications.
"""

import os
import secrets
import unittest

from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app


class TestDay19APISecurity(unittest.TestCase):

    def setUp(self):

        self.tokens = {
            f"CARBON_{role}_TOKEN": (
                secrets.token_urlsafe(40)
            )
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

    def headers(self, role="OFFICER"):

        return {
            "Authorization": (
                "Bearer "
                + self.tokens[
                    f"CARBON_{role}_TOKEN"
                ]
            )
        }

    def scenario_payload(self):

        return {
            "district": "Anuradhapura",
            "species": "Jackfruit",
            "number_of_trees": 10,
        }

    # --------------------------------------
    # TEST 1 - Missing authentication
    # --------------------------------------

    def test_missing_authentication(self):

        endpoints = [
            "/api/trees?limit=5",
            "/api/tree-map?limit=5",
            "/api/district-summary",
            "/api/ghg-observations?limit=5",
            "/api/scenario-planner/options",
        ]

        for endpoint in endpoints:

            with self.subTest(endpoint=endpoint):

                response = self.client.get(
                    endpoint
                )

                self.assertEqual(
                    response.status_code,
                    401,
                    f"{endpoint}: {response.text}",
                )

    # --------------------------------------
    # TEST 2 - Invalid access token
    # --------------------------------------

    def test_invalid_token(self):

        response = self.client.get(
            "/api/trees",
            headers={
                "Authorization": (
                    "Bearer invalid-development-token"
                )
            },
        )

        self.assertEqual(
            response.status_code,
            401,
        )

    # --------------------------------------
    # TEST 3 - Farmer permissions
    # --------------------------------------

    def test_farmer_restrictions(self):

        endpoints = [
            "/api/trees",
            "/api/district-summary",
            "/api/ghg-observations",
        ]

        for endpoint in endpoints:

            with self.subTest(endpoint=endpoint):

                response = self.client.get(
                    endpoint,
                    headers=self.headers("FARMER"),
                )

                self.assertEqual(
                    response.status_code,
                    403,
                    response.text,
                )

        scenario = self.client.post(
            "/api/scenario-planner/run",
            json=self.scenario_payload(),
            headers=self.headers("FARMER"),
        )

        self.assertEqual(
            scenario.status_code,
            403,
        )

    # --------------------------------------
    # TEST 4 - Officer permissions
    # --------------------------------------

    def test_officer_access(self):

        endpoints = [
            "/api/trees?limit=5",
            "/api/tree-map?limit=5",
            "/api/district-summary",
            "/api/ghg-observations?limit=5",
            "/api/scenario-planner/options",
        ]

        for endpoint in endpoints:

            with self.subTest(endpoint=endpoint):

                response = self.client.get(
                    endpoint,
                    headers=self.headers("OFFICER"),
                )

                self.assertEqual(
                    response.status_code,
                    200,
                    f"{endpoint}: {response.text[:500]}",
                )

    # --------------------------------------
    # TEST 5 - Input validation
    # --------------------------------------

    def test_invalid_api_inputs(self):

        invalid_requests = [
            (
                "/api/trees",
                {"limit": "100000"},
            ),
            (
                "/api/trees",
                {"limit": "1 OR 1=1"},
            ),
            (
                "/api/ghg-observations",
                {"gas": "INVALID_GAS"},
            ),
            (
                "/api/ghg-observations",
                {"limit": "-5"},
            ),
        ]

        for endpoint, params in invalid_requests:

            with self.subTest(
                endpoint=endpoint,
                params=params,
            ):

                response = self.client.get(
                    endpoint,
                    params=params,
                    headers=self.headers(),
                )

                self.assertEqual(
                    response.status_code,
                    422,
                    response.text,
                )

    # --------------------------------------
    # TEST 6 - Scientific output integrity
    # --------------------------------------

    def test_scenario_output_integrity(self):

        response = self.client.post(
            "/api/scenario-planner/run",
            json=self.scenario_payload(),
            headers=self.headers(),
        )

        self.assertEqual(
            response.status_code,
            200,
            response.text,
        )

        data = response.json()

        self.assertEqual(
            data["scenario_type"],
            "hypothetical_research_demonstration",
        )

        self.assertFalse(
            data["metric"]["is_verified"]
        )

        self.assertFalse(
            data["metric"]["is_carbon_credit"]
        )

        self.assertFalse(
            data["metric"]["is_net_removal"]
        )

        self.assertFalse(
            data["database_modified"]
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
