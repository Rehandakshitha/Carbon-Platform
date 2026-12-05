import os
import unittest

from datetime import date, datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

from app.main import TreePreview, MeasurementPreview
from app.advanced_validation import (
    DatabaseCheckUnavailable,
    readonly_cursor,
    validate_against_database
)


def make_tree(**changes):
    values = {
        "plot_id": 23,
        "species_id": 24,
        "tree_tag": "TREE-001"
    }
    values.update(changes)
    return TreePreview(**values)


def make_measurement(**changes):
    values = {
        "tree_id": 1,
        "measured_at": (
            datetime.now(timezone.utc)
            - timedelta(days=1)
        ),
        "dbh_cm": 25.0
    }
    values.update(changes)
    return MeasurementPreview(**values)


def mock_cursor(*answers):
    cursor = MagicMock()
    cursor.fetchone.side_effect = [
        (answer,) for answer in answers
    ]
    return cursor


class TestAdvancedValidation(unittest.TestCase):

    def test_tree_valid(self):
        cursor = mock_cursor(True, True, False)

        result = validate_against_database(
            "tree", make_tree(), cursor
        )

        self.assertEqual(result["errors"], [])
        self.assertTrue(result["references_exist"])

    def test_missing_plot(self):
        cursor = mock_cursor(False, True)

        result = validate_against_database(
            "tree", make_tree(), cursor
        )

        self.assertFalse(result["references_exist"])
        self.assertTrue(
            any("Plot ID" in e for e in result["errors"])
        )

    def test_missing_species(self):
        cursor = mock_cursor(True, False, False)

        result = validate_against_database(
            "tree", make_tree(), cursor
        )

        self.assertTrue(
            any("Species ID" in e for e in result["errors"])
        )

    def test_duplicate_tree(self):
        cursor = mock_cursor(True, True, True)

        result = validate_against_database(
            "tree", make_tree(), cursor
        )

        self.assertTrue(result["database_duplicate_found"])

    def test_tree_without_tag(self):
        cursor = mock_cursor(True, True)

        result = validate_against_database(
            "tree",
            make_tree(tree_tag=None),
            cursor
        )

        self.assertEqual(result["errors"], [])
        self.assertEqual(cursor.execute.call_count, 2)

    def test_future_planting_date(self):
        cursor = mock_cursor(True, True, False)

        result = validate_against_database(
            "tree",
            make_tree(
                planted_on=date.today()
                + timedelta(days=5)
            ),
            cursor
        )

        self.assertTrue(
            any("future" in e for e in result["errors"])
        )

    def test_age_mismatch_warning(self):
        cursor = mock_cursor(True, True, False)

        result = validate_against_database(
            "tree",
            make_tree(
                planted_on=date.today()
                - timedelta(days=3650),
                approximate_age_years=1
            ),
            cursor
        )

        self.assertGreater(len(result["warnings"]), 0)

    def test_measurement_valid(self):
        cursor = mock_cursor(True, False)

        result = validate_against_database(
            "measurement",
            make_measurement(),
            cursor
        )

        self.assertEqual(result["errors"], [])

    def test_missing_tree(self):
        cursor = mock_cursor(False)

        result = validate_against_database(
            "measurement",
            make_measurement(),
            cursor
        )

        self.assertFalse(result["references_exist"])

    def test_duplicate_measurement(self):
        cursor = mock_cursor(True, True)

        result = validate_against_database(
            "measurement",
            make_measurement(),
            cursor
        )

        self.assertTrue(result["database_duplicate_found"])

    def test_future_measurement(self):
        cursor = mock_cursor(True, False)

        result = validate_against_database(
            "measurement",
            make_measurement(
                measured_at=datetime.now(timezone.utc)
                + timedelta(days=1)
            ),
            cursor
        )

        self.assertTrue(
            any("future" in e for e in result["errors"])
        )

    def test_unusual_dbh_warning(self):
        cursor = mock_cursor(True, False)

        result = validate_against_database(
            "measurement",
            make_measurement(dbh_cm=450),
            cursor
        )

        self.assertGreater(len(result["warnings"]), 0)

    def test_parameterized_sql(self):
        cursor = mock_cursor(True, True, False)

        validate_against_database(
            "tree", make_tree(), cursor
        )

        self.assertEqual(cursor.execute.call_count, 3)

        for call in cursor.execute.call_args_list:
            self.assertIn("%s", call.args[0])

    def test_missing_database_configuration(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(
                DatabaseCheckUnavailable
            ):
                with readonly_cursor():
                    pass


if __name__ == "__main__":
    unittest.main(verbosity=2)