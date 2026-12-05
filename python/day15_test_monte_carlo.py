
import csv
import math
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from day15_monte_carlo import (
    BASELINE,
    PARAMETER_RANGES,
    RESULT_COLUMN,
    SYNTHETIC,
    sample_parameters,
    predict_carbon_stock_change,
    run_monte_carlo,
    save_results
)


class TestMonteCarlo(unittest.TestCase):

    def test_baseline_growth(self):

        value = predict_carbon_stock_change(
            BASELINE
        )

        self.assertGreater(value, 65)
        self.assertLess(value, 67)

    def test_sample_within_ranges(self):

        rng = random.Random(123)

        sample = sample_parameters(rng)

        for name, (low, high) in (
            PARAMETER_RANGES.items()
        ):
            self.assertGreaterEqual(
                sample[name], low
            )

            self.assertLessEqual(
                sample[name], high
            )

    def test_correct_number_of_runs(self):

        records = run_monte_carlo(
            n_runs=1000
        )

        self.assertEqual(
            len(records), 1000
        )

    def test_reproducible_seed(self):

        first = run_monte_carlo(
            n_runs=10,
            seed=123
        )

        second = run_monte_carlo(
            n_runs=10,
            seed=123
        )

        self.assertEqual(
            first, second
        )

    def test_different_seeds(self):

        first = run_monte_carlo(
            n_runs=10,
            seed=111
        )

        second = run_monte_carlo(
            n_runs=10,
            seed=222
        )

        self.assertNotEqual(
            first, second
        )

    def test_results_vary(self):

        records = run_monte_carlo(
            n_runs=100
        )

        results = [
            row[RESULT_COLUMN]
            for row in records
        ]

        self.assertGreater(
            max(results),
            min(results)
        )

    def test_all_outputs_finite(self):

        records = run_monte_carlo(
            n_runs=100
        )

        for row in records:
            self.assertTrue(
                math.isfinite(
                    row[RESULT_COLUMN]
                )
            )

    def test_all_outputs_nonnegative(self):

        records = run_monte_carlo(
            n_runs=100
        )

        for row in records:
            self.assertGreaterEqual(
                row[RESULT_COLUMN],
                0
            )

    def test_invalid_run_count(self):

        for count in (0, -1, True, 1.5):

            with self.subTest(count=count):
                with self.assertRaises(
                    ValueError
                ):
                    run_monte_carlo(
                        n_runs=count
                    )

    def test_provenance(self):

        records = run_monte_carlo(
            n_runs=10
        )

        for row in records:

            self.assertEqual(
                row["provenance"],
                SYNTHETIC
            )

            self.assertFalse(
                row["scientifically_approved"]
            )

            self.assertFalse(
                row[
                    "net_co2_removal_calculated"
                ]
            )

    def test_csv_saved(self):

        records = run_monte_carlo(
            n_runs=5
        )

        with tempfile.TemporaryDirectory() as temp:

            with patch(
                "day15_monte_carlo.OUTPUT_DIRECTORY",
                Path(temp)
            ):
                csv_path, metadata_path = (
                    save_results(records)
                )

                self.assertTrue(
                    csv_path.exists()
                )

                self.assertTrue(
                    metadata_path.exists()
                )

                with csv_path.open(
                    newline="",
                    encoding="utf-8"
                ) as file:

                    saved = list(
                        csv.DictReader(file)
                    )

                self.assertEqual(
                    len(saved), 5
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
