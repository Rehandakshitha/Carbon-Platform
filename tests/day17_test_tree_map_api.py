"""
DAY 17 - TREE MAP API UNIT TESTS

Uses mocked PostgreSQL responses.
No database records are modified.
"""

import os
import unittest

from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

from app.advanced_validation import (
    DatabaseCheckUnavailable
)


TOKENS = {
    "CARBON_FARMER_TOKEN": "f" * 40,
    "CARBON_OFFICER_TOKEN": "o" * 40,
    "CARBON_ADMIN_TOKEN": "a" * 40,
    "CARBON_AUDITOR_TOKEN": "u" * 40
}


def sample_tree_point():

    return (
        1,
        "DAY17_SYNTHETIC_MAP_001",
        "unknown",
        1,
        "DAY9_DEMO_PLOT",
        1,
        "Coconut",
        6.848483,
        80.028960
    )


class TestTreeMapAPI(unittest.TestCase):

    def setUp(self):

        environment = patch.dict(
            os.environ,
            TOKENS
        )

        environment.start()

        self.addCleanup(
            environment.stop
        )

        self.client = TestClient(app)

        self.addCleanup(
            self.client.close
        )

    def headers(self, role):

        token = TOKENS[
            "CARBON_"
            + role.upper()
            + "_TOKEN"
        ]

        return {
            "Authorization": "Bearer " + token
        }

    def request_with_cursor(
        self,
        cursor,
        role="officer"
    ):

        @contextmanager
        def fake_cursor():
            yield cursor

        with patch(
            "app.tree_map_api.readonly_cursor",
            fake_cursor
        ):

            return self.client.get(
                "/api/tree-map",
                headers=self.headers(role)
            )

    # --------------------------------------
    # 1. Authentication required
    # --------------------------------------

    def test_authentication_required(self):

        response = self.client.get(
            "/api/tree-map"
        )

        self.assertEqual(
            response.status_code,
            401
        )

    # --------------------------------------
    # 2. Farmer access restricted
    # --------------------------------------

    def test_farmer_access_restricted(self):

        response = self.client.get(
            "/api/tree-map",
            headers=self.headers("farmer")
        )

        self.assertEqual(
            response.status_code,
            403
        )

    # --------------------------------------
    # 3. Empty map
    # --------------------------------------

    def test_empty_map(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = (0,)

        cursor.fetchall.return_value = []

        response = self.request_with_cursor(
            cursor
        )

        self.assertEqual(
            response.status_code,
            200
        )

        data = response.json()

        self.assertEqual(
            data["total_locations"],
            0
        )

        self.assertEqual(
            data["points"],
            []
        )

    # --------------------------------------
    # 4. Valid tree location
    # --------------------------------------

    def test_map_returns_tree(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = (1,)

        cursor.fetchall.return_value = [
            sample_tree_point()
        ]

        response = self.request_with_cursor(
            cursor
        )

        self.assertEqual(
            response.status_code,
            200
        )

        point = response.json()["points"][0]

        self.assertEqual(
            point["tree_id"],
            1
        )

        self.assertEqual(
            point["species_name"],
            "Coconut"
        )

        self.assertAlmostEqual(
            point["latitude"],
            6.848483
        )

        self.assertTrue(
            point["is_synthetic_demo"]
        )

    # --------------------------------------
    # 5. Invalid limit
    # --------------------------------------

    def test_invalid_limit(self):

        response = self.client.get(
            "/api/tree-map?limit=2000",
            headers=self.headers("officer")
        )

        self.assertEqual(
            response.status_code,
            422
        )

    # --------------------------------------
    # 6. Database failure
    # --------------------------------------

    def test_database_unavailable(self):

        @contextmanager
        def broken_cursor():

            raise DatabaseCheckUnavailable(
                "Database unavailable"
            )

            yield

        with patch(
            "app.tree_map_api.readonly_cursor",
            broken_cursor
        ):

            response = self.client.get(
                "/api/tree-map",
                headers=self.headers("officer")
            )

        self.assertEqual(
            response.status_code,
            503
        )

    # --------------------------------------
    # 7. Auditor access
    # --------------------------------------

    def test_auditor_can_read_map(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = (0,)

        cursor.fetchall.return_value = []

        response = self.request_with_cursor(
            cursor,
            role="auditor"
        )

        self.assertEqual(
            response.status_code,
            200
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)