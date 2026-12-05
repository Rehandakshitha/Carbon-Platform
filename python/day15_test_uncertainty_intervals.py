
import csv
import json
import math
import tempfile
import unittest
from pathlib import Path

from day15_monte_carlo import (
    RESULT_COLUMN,
    SYNTHETIC
)

from day15_uncertainty_intervals import (
    calculate_uncertainty_summary,
    load_simulation_records,
    validate_run_metadata,
    save_uncertainty_summary
)


def make_records(values):

    return [
        {
            "provenance": SYNTHETIC,
            RESULT_COLUMN: value
        }
        for value in values
    ]


def make_metadata(count):

    return {
        "status": SYNTHETIC,
        "n_runs": count,
        "output_metric": RESULT_COLUMN,
        "sampling_distribution": (
            "INDEPENDENT_UNIFORM"
        ),
        "net_co2_removal_calculated": False
    }


class TestUncertaintyIntervals(
    unittest.TestCase
):

    def test_known_percentiles(self):

        result = calculate_uncertainty_summary(
            make_records([10, 20, 30, 40, 50])
        )

        self.assertAlmostEqual(
            result["p5"], 12.0
        )

        self.assertAlmostEqual(
            result["median"], 30.0
        )

        self.assertAlmostEqual(
            result["p95"], 48.0
        )

    def test_mean_and_range(self):

        result = calculate_uncertainty_summary(
            make_records([10, 20, 30, 40, 50])
        )

        self.assertEqual(result["minimum"], 10)
        self.assertEqual(result["mean"], 30)
        self.assertEqual(result["maximum"], 50)

    def test_single_record(self):

        result = calculate_uncertainty_summary(
            make_records([42])
        )

        self.assertEqual(result["p5"], 42)
        self.assertEqual(result["median"], 42)
        self.assertEqual(result["p95"], 42)

    def test_percentile_order(self):

        result = calculate_uncertainty_summary(
            make_records([5, 10, 20, 30, 100])
        )

        self.assertLessEqual(
            result["p5"],
            result["median"]
        )

        self.assertLessEqual(
            result["median"],
            result["p95"]
        )

    def test_empty_records_rejected(self):

        with self.assertRaises(ValueError):
            calculate_uncertainty_summary([])

    def test_negative_result_rejected(self):

        with self.assertRaises(ValueError):
            calculate_uncertainty_summary(
                make_records([10, -5, 20])
            )

    def test_nonfinite_result_rejected(self):

        with self.assertRaises(ValueError):
            calculate_uncertainty_summary(
                make_records([10, math.nan, 20])
            )

    def test_wrong_provenance_rejected(self):

        records = make_records([10, 20])

        records[0]["provenance"] = (
            "UNVERIFIED_REAL_DATA"
        )

        with self.assertRaises(ValueError):
            calculate_uncertainty_summary(
                records
            )

    def test_missing_metric_rejected(self):

        records = make_records([10, 20])

        del records[0][RESULT_COLUMN]

        with self.assertRaises(ValueError):
            calculate_uncertainty_summary(
                records
            )

    def test_csv_loading(self):

        records = make_records([10, 20, 30])

        with tempfile.TemporaryDirectory() as temp:

            path = Path(temp) / "sample.csv"

            with path.open(
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "provenance",
                        RESULT_COLUMN
                    ]
                )

                writer.writeheader()
                writer.writerows(records)

            loaded = load_simulation_records(
                path
            )

            result = calculate_uncertainty_summary(
                loaded
            )

            self.assertEqual(
                result["simulation_count"],
                3
            )

            self.assertAlmostEqual(
                result["median"],
                20
            )

    def test_valid_metadata(self):

        self.assertTrue(
            validate_run_metadata(
                make_metadata(1000),
                1000
            )
        )

    def test_metadata_mismatch_rejected(self):

        with self.assertRaises(ValueError):
            validate_run_metadata(
                make_metadata(1000),
                999
            )

    def test_json_saved(self):

        result = calculate_uncertainty_summary(
            make_records([10, 20, 30])
        )

        with tempfile.TemporaryDirectory() as temp:

            destination = (
                Path(temp) / "summary.json"
            )

            path = save_uncertainty_summary(
                result,
                destination
            )

            self.assertTrue(path.exists())

            with path.open(
                "r",
                encoding="utf-8"
            ) as file:
                saved = json.load(file)

            self.assertEqual(
                saved["simulation_count"],
                3
            )

            self.assertFalse(
                saved[
                    "validated_confidence_interval"
                ]
            )

            self.assertFalse(
                saved["net_co2_removal_calculated"]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
