import os
import unittest

from contextlib import contextmanager
from datetime import date
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app


TOKENS = {
    "CARBON_FARMER_TOKEN": "f" * 40,
    "CARBON_OFFICER_TOKEN": "o" * 40,
    "CARBON_ADMIN_TOKEN": "a" * 40,
    "CARBON_AUDITOR_TOKEN": "u" * 40
}


def tree_row():

    return (
        7,                   # tree_id
        "TREE-007",          # tree_tag
        "active",            # status
        date(2021, 3, 1),    # planted_on
        5,                   # approximate_age_years
        1,                   # plot_id
        "PLOT-1",            # plot_code
        1,                   # species_id
        "Coconut",           # common_name
        "Cocos nucifera",    # scientific_name
        "confirmed",         # identity_status
        None,                # measurement_id
        None,                # measured_at
        None,                # dbh_cm
        None,                # height_m
        None,                # latitude
        None                 # longitude
    )


class TestTreesAPI(unittest.TestCase):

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
            "CARBON_" + role.upper() + "_TOKEN"
        ]

        return {
            "Authorization": "Bearer " + token
        }

    def request_with_cursor(
        self,
        cursor,
        path,
        role="officer"
    ):

        @contextmanager
        def fake_cursor():
            yield cursor

        with patch(
            "app.trees_api.readonly_cursor",
            fake_cursor
        ):

            return self.client.get(
                path,
                headers=self.headers(role)
            )

    def test_requires_authentication(self):

        response = self.client.get(
            "/api/trees"
        )

        self.assertEqual(
            response.status_code,
            401
        )

    def test_farmer_access_restricted(self):

        response = self.client.get(
            "/api/trees",
            headers=self.headers("farmer")
        )

        self.assertEqual(
            response.status_code,
            403
        )

    def test_empty_registry(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = (0,)
        cursor.fetchall.return_value = []

        response = self.request_with_cursor(
            cursor,
            "/api/trees"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        data = response.json()

        self.assertEqual(data["total"], 0)
        self.assertEqual(data["items"], [])

    def test_registry_returns_tree(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = (1,)
        cursor.fetchall.return_value = [
            tree_row()
        ]

        response = self.request_with_cursor(
            cursor,
            "/api/trees"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        data = response.json()

        self.assertEqual(data["total"], 1)

        self.assertEqual(
            data["items"][0]["tree_id"],
            7
        )

        self.assertEqual(
            data["items"][0]["species"]["common_name"],
            "Coconut"
        )

    def test_missing_tree_returns_404(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = None

        response = self.request_with_cursor(
            cursor,
            "/api/trees/999"
        )

        self.assertEqual(
            response.status_code,
            404
        )

    def test_tree_details(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = tree_row()

        response = self.request_with_cursor(
            cursor,
            "/api/trees/7",
            role="admin"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["tree"]["tree_tag"],
            "TREE-007"
        )

    def test_invalid_limit(self):

        response = self.client.get(
            "/api/trees?limit=1000",
            headers=self.headers("officer")
        )

        self.assertEqual(
            response.status_code,
            422
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)