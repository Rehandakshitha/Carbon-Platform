
import unittest

from app.main import (
    TreePreview,
    MeasurementPreview
)

from app.bulk_upload import (
    MAX_FILE_BYTES,
    parse_csv_content
)


def tree_csv(text):
    return parse_csv_content(
        text.encode("utf-8"),
        "tree",
        TreePreview
    )


def measurement_csv(text):
    return parse_csv_content(
        text.encode("utf-8"),
        "measurement",
        MeasurementPreview
    )


class TestBulkUpload(unittest.TestCase):

    def test_valid_tree(self):
        result = tree_csv(
            "plot_id,species_id,tree_tag\n"
            "1,2,T-001\n"
        )

        self.assertEqual(result["valid_rows"], 1)
        self.assertEqual(result["invalid_rows"], 0)

    def test_missing_species_id(self):
        result = tree_csv(
            "plot_id,species_id\n"
            "1,\n"
        )

        self.assertEqual(result["invalid_rows"], 1)

    def test_duplicate_tree_tag(self):
        result = tree_csv(
            "plot_id,species_id,tree_tag\n"
            "1,2,T-001\n"
            "1,2,T-001\n"
        )

        self.assertEqual(result["valid_rows"], 1)
        self.assertEqual(result["invalid_rows"], 1)

    def test_same_tag_different_plots(self):
        result = tree_csv(
            "plot_id,species_id,tree_tag\n"
            "1,2,T-001\n"
            "2,2,T-001\n"
        )

        self.assertEqual(result["valid_rows"], 2)

    def test_valid_measurement(self):
        result = measurement_csv(
            "tree_id,measured_at,dbh_cm\n"
            "1,2026-11-27T10:00:00+05:30,15\n"
        )

        self.assertEqual(result["valid_rows"], 1)

    def test_missing_measurement_value(self):
        result = measurement_csv(
            "tree_id,measured_at\n"
            "1,2026-11-27T10:00:00+05:30\n"
        )

        self.assertEqual(result["invalid_rows"], 1)

    def test_naive_timestamp_rejected(self):
        result = measurement_csv(
            "tree_id,measured_at,dbh_cm\n"
            "1,2026-11-27T10:00:00,15\n"
        )

        self.assertEqual(result["invalid_rows"], 1)

    def test_duplicate_measurement(self):
        result = measurement_csv(
            "tree_id,measured_at,dbh_cm\n"
            "1,2026-11-27T10:00:00+05:30,15\n"
            "1,2026-11-27T04:30:00+00:00,15\n"
        )

        self.assertEqual(result["invalid_rows"], 1)

    def test_missing_required_column(self):
        with self.assertRaises(ValueError):
            tree_csv(
                "plot_id,tree_tag\n"
                "1,T-001\n"
            )

    def test_unknown_column(self):
        with self.assertRaises(ValueError):
            tree_csv(
                "plot_id,species_id,unknown\n"
                "1,2,value\n"
            )

    def test_file_limit(self):
        with self.assertRaises(ValueError):
            parse_csv_content(
                b"x" * (MAX_FILE_BYTES + 1),
                "tree",
                TreePreview
            )

    def test_invalid_encoding(self):
        with self.assertRaises(ValueError):
            parse_csv_content(
                b"\xff\xfe",
                "tree",
                TreePreview
            )

    def test_no_database_writes(self):
        result = tree_csv(
            "plot_id,species_id\n"
            "1,2\n"
        )

        self.assertFalse(
            result["database_saved"]
        )

        self.assertFalse(
            result["production_ready"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
