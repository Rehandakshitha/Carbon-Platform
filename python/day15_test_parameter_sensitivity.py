
import json
import math
import tempfile
import unittest
from pathlib import Path

from day15_monte_carlo import (
    BASELINE,
    PARAMETER_RANGES,
    RESULT_COLUMN,
    SYNTHETIC,
    predict_carbon_stock_change,
    run_monte_carlo
)

from day15_parameter_sensitivity import (
    calculate_oat_sensitivity,
    calculate_spearman_sensitivity,
    save_sensitivity_outputs
)


class TestParameterSensitivity(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.oat = calculate_oat_sensitivity()

        cls.samples = run_monte_carlo(
            n_runs=100,
            seed=123
        )

        cls.correlations = (
            calculate_spearman_sensitivity(
                cls.samples
            )
        )

    def test_oat_parameter_count(self):
        self.assertEqual(
            len(self.oat),
            len(PARAMETER_RANGES)
        )

    def test_oat_all_parameters_present(self):
        self.assertEqual(
            {r["parameter"] for r in self.oat},
            set(PARAMETER_RANGES)
        )

    def test_oat_sorted(self):
        swings = [
            r["absolute_output_swing_kg_co2eq"]
            for r in self.oat
        ]

        self.assertEqual(
            swings,
            sorted(swings, reverse=True)
        )

    def test_oat_nonnegative_swing(self):
        for row in self.oat:
            self.assertGreaterEqual(
                row["absolute_output_swing_kg_co2eq"],
                0
            )

    def test_oat_finite_values(self):
        for row in self.oat:
            self.assertTrue(
                math.isfinite(
                    row["swing_percent_of_baseline"]
                )
            )

    def test_oat_invalid_range(self):
        ranges = dict(PARAMETER_RANGES)
        ranges["light"] = (1.1, 0.9)

        with self.assertRaises(ValueError):
            calculate_oat_sensitivity(
                ranges=ranges
            )

    def test_oat_baseline_outside_range(self):
        baseline = dict(BASELINE)
        baseline["light"] = 1.15

        with self.assertRaises(ValueError):
            calculate_oat_sensitivity(
                baseline=baseline
            )

    def test_correlation_parameter_count(self):
        self.assertEqual(
            len(self.correlations),
            len(PARAMETER_RANGES)
        )

    def test_correlation_bounds(self):
        for row in self.correlations:
            self.assertGreaterEqual(
                row["spearman_rho"],
                -1.000001
            )
            self.assertLessEqual(
                row["spearman_rho"],
                1.000001
            )

    def test_correlation_sorted(self):
        values = [
            r["absolute_spearman_rho"]
            for r in self.correlations
        ]

        self.assertEqual(
            values,
            sorted(values, reverse=True)
        )

    def test_known_positive_rank_correlation(self):
        records = []

        for i in range(1, 6):
            record = dict(BASELINE)
            record["growth_rate_per_year"] = (
                0.07 + i * 0.01
            )
            record[RESULT_COLUMN] = i * 10
            record["provenance"] = SYNTHETIC
            records.append(record)

        results = calculate_spearman_sensitivity(
            records
        )

        growth = next(
            r for r in results
            if r["parameter"]
            == "growth_rate_per_year"
        )

        self.assertAlmostEqual(
            growth["spearman_rho"],
            1.0
        )

    def test_invalid_provenance(self):
        records = [
            dict(row)
            for row in self.samples[:5]
        ]

        records[0]["provenance"] = (
            "UNVERIFIED_REAL_DATA"
        )

        with self.assertRaises(ValueError):
            calculate_spearman_sensitivity(
                records
            )

    def test_missing_output(self):
        records = [
            dict(row)
            for row in self.samples[:5]
        ]

        del records[0][RESULT_COLUMN]

        with self.assertRaises(ValueError):
            calculate_spearman_sensitivity(
                records
            )

    def test_too_few_records(self):
        with self.assertRaises(ValueError):
            calculate_spearman_sensitivity(
                self.samples[:2]
            )

    def test_reports_saved(self):
        baseline = predict_carbon_stock_change(
            BASELINE
        )

        with tempfile.TemporaryDirectory() as temp:
            paths = save_sensitivity_outputs(
                self.oat,
                self.correlations,
                baseline,
                destination=Path(temp)
            )

            self.assertEqual(len(paths), 5)

            for path in paths:
                self.assertTrue(path.exists())

            with paths[2].open(
                "r",
                encoding="utf-8"
            ) as file:
                summary = json.load(file)

            self.assertFalse(
                summary["scientifically_approved"]
            )

            self.assertFalse(
                summary[
                    "net_co2_removal_calculated"
                ]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
