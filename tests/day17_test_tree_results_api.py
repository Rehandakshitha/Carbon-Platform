"""
DAY 17 - PER-TREE CO2 RESULTS API TESTS

Mocked PostgreSQL responses.
No database changes.
"""

import os
import unittest

from contextlib import contextmanager
from datetime import date, datetime, timezone
from decimal import Decimal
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


def demo_tree():

    return (
        1,
        "DAY17_SYNTHETIC_MAP_001"
    )


def example_result():

    # Test fixture only.
    # Not a real CO2 calculation.

    return (
        10,
        5,
        "research-test-v1",
        3,
        "completed",
        datetime(
            2026, 11, 20,
            tzinfo=timezone.utc
        ),
        date(2024, 1, 1),
        date(2024, 12, 31),
        Decimal("12.50"),
        Decimal("18.75"),
        Decimal("26.25"),
        40,
        "modelled_unverified",
        datetime(
            2026, 11, 20,
            tzinfo=timezone.utc
        )
    )


class TestTreeResultsAPI(unittest.TestCase):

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
        tree_id=1,
        role="officer"
    ):

        @contextmanager
        def fake_cursor():
            yield cursor

        with patch(
            "app.tree_results_api.readonly_cursor",
            fake_cursor
        ):

            return self.client.get(
                f"/api/tree-results/{tree_id}",
                headers=self.headers(role)
            )

    # ======================================
    # TEST 1: AUTHENTICATION
    # ======================================

    def test_requires_authentication(self):

        response = self.client.get(
            "/api/tree-results/1"
        )

        self.assertEqual(
            response.status_code,
            401
        )

    # ======================================
    # TEST 2: FARMER RESTRICTION
    # ======================================

    def test_farmer_restricted(self):

        response = self.client.get(
            "/api/tree-results/1",
            headers=self.headers("farmer")
        )

        self.assertEqual(
            response.status_code,
            403
        )

    # ======================================
    # TEST 3: UNKNOWN TREE
    # ======================================

    def test_missing_tree(self):

        cursor = MagicMock()

        cursor.fetchone.return_value = None

        response = self.request_with_cursor(
            cursor
        )

        self.assertEqual(
            response.status_code,
            404
        )

    # ======================================
    # TEST 4: TREE WITHOUT RESULTS
    # ======================================

    def test_missing_model_result(self):

        cursor = MagicMock()

        cursor.fetchone.side_effect = [
            demo_tree(),
            None
        ]

        response = self.request_with_cursor(
            cursor
        )

        self.assertEqual(
            response.status_code,
            200
        )

        data = response.json()

        self.assertEqual(
            data["status"],
            "no_result"
        )

        self.assertIsNone(
            data["result"]
        )

        self.assertFalse(
            data["model_result_available"]
        )

        self.assertTrue(
            data["is_synthetic_demo"]
        )

    # ======================================
    # TEST 5: AVAILABLE RESULT
    # ======================================

    def test_available_result(self):

        cursor = MagicMock()

        cursor.fetchone.side_effect = [
            demo_tree(),
            example_result()
        ]

        response = self.request_with_cursor(
            cursor
        )

        self.assertEqual(
            response.status_code,
            200
        )

        data = response.json()

        self.assertEqual(
            data["status"],
            "available"
        )

        self.assertAlmostEqual(
            data["result"]["uncertainty"][
                "median_kgco2e"
            ],
            18.75
        )

        self.assertEqual(
            data["result"]["verification_status"],
            "modelled_unverified"
        )

    # ======================================
    # TEST 6: UNCERTAINTY ORDER
    # ======================================

    def test_uncertainty_values(self):

        cursor = MagicMock()

        cursor.fetchone.side_effect = [
            demo_tree(),
            example_result()
        ]

        response = self.request_with_cursor(
            cursor
        )

        values = response.json()[
            "result"
        ]["uncertainty"]

        self.assertLessEqual(
            values["p05_kgco2e"],
            values["median_kgco2e"]
        )

        self.assertLessEqual(
            values["median_kgco2e"],
            values["p95_kgco2e"]
        )

    # ======================================
    # TEST 7: INVALID TREE ID
    # ======================================

    def test_invalid_tree_id(self):

        response = self.client.get(
            "/api/tree-results/0",
            headers=self.headers("officer")
        )

        self.assertEqual(
            response.status_code,
            422
        )

    # ======================================
    # TEST 8: DATABASE UNAVAILABLE
    # ======================================

    def test_database_unavailable(self):

        @contextmanager
        def broken_cursor():

            raise DatabaseCheckUnavailable(
                "Database unavailable"
            )

            yield

        with patch(
            "app.tree_results_api.readonly_cursor",
            broken_cursor
        ):

            response = self.client.get(
                "/api/tree-results/1",
                headers=self.headers("officer")
            )

        self.assertEqual(
            response.status_code,
            503
        )

    # ======================================
    # TEST 9: COMPLETED MODEL RUN FILTER
    # ======================================

    def test_only_completed_model_runs(self):

        cursor = MagicMock()

        cursor.fetchone.side_effect = [
            demo_tree(),
            None
        ]

        response = self.request_with_cursor(
            cursor
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            cursor.execute.call_count,
            2
        )

        result_sql = (
            cursor.execute.call_args_list[1]
            .args[0]
        )

        self.assertIn(
            "mr.run_status = 'completed'",
            result_sql
        )

        self.assertIn(
            "r.tree_id = %s",
            result_sql
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )