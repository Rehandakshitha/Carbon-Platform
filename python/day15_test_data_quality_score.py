
import json
import math
import tempfile
import unittest
from pathlib import Path

from day15_data_quality_score import (
    TIER_POINTS,
    calculate_data_quality_score,
    calculate_freshness_points,
    save_quality_score
)


BASE = {
    "model_tier": "TIER2",
    "sensor_coverage_fraction": None,
    "measurement_age_days": None,
    "gapfilled_fraction": None,
    "approved_parameter_fraction": 0.0,
    "provenance": "SYNTHETIC_TEST_ONLY"
}


def calculate(**changes):
    values = dict(BASE)
    values.update(changes)

    return calculate_data_quality_score(
        **values
    )


class TestDataQualityScore(unittest.TestCase):

    def test_synthetic_baseline(self):
        result = calculate()

        self.assertEqual(
            result["demonstration_score_0_100"],
            10.0
        )

    def test_perfect_hypothetical_inputs(self):
        result = calculate(
            model_tier="TIER3B",
            sensor_coverage_fraction=1.0,
            measurement_age_days=0,
            gapfilled_fraction=0.0,
            approved_parameter_fraction=1.0
        )

        self.assertEqual(
            result["demonstration_score_0_100"],
            100.0
        )

        # Even a perfect hypothetical score
        # is NOT a validated quality rating.
        self.assertIsNone(
            result["validated_quality_score_0_100"]
        )

    def test_tier_score_increases(self):
        self.assertEqual(
            TIER_POINTS["TIER1"], 5.0
        )

        self.assertEqual(
            TIER_POINTS["TIER2"], 10.0
        )

        self.assertEqual(
            TIER_POINTS["TIER3A"], 15.0
        )

        self.assertEqual(
            TIER_POINTS["TIER3B"], 20.0
        )

    def test_sensor_coverage_increases_score(self):
        low = calculate(
            sensor_coverage_fraction=0.2
        )

        high = calculate(
            sensor_coverage_fraction=0.8
        )

        self.assertGreater(
            high["demonstration_score_0_100"],
            low["demonstration_score_0_100"]
        )

    def test_fresher_measurement(self):
        self.assertGreater(
            calculate_freshness_points(15),
            calculate_freshness_points(500)
        )

    def test_less_gap_filling(self):
        low_quality = calculate(
            gapfilled_fraction=0.9
        )

        high_quality = calculate(
            gapfilled_fraction=0.1
        )

        self.assertGreater(
            high_quality["demonstration_score_0_100"],
            low_quality["demonstration_score_0_100"]
        )

    def test_parameter_approval_effect(self):
        low = calculate(
            approved_parameter_fraction=0
        )

        high = calculate(
            approved_parameter_fraction=1
        )

        self.assertGreater(
            high["demonstration_score_0_100"],
            low["demonstration_score_0_100"]
        )

    def test_unknown_evidence_has_no_points(self):
        result = calculate()

        components = result["score_components"]

        self.assertEqual(
            components["sensor_coverage"], 0
        )

        self.assertEqual(
            components["measurement_freshness"],
            0
        )

        self.assertEqual(
            components["gap_filling"], 0
        )

    def test_invalid_tier(self):
        with self.assertRaises(ValueError):
            calculate(
                model_tier="UNKNOWN"
            )

    def test_invalid_provenance(self):
        with self.assertRaises(ValueError):
            calculate(
                provenance="REAL_DATA"
            )

    def test_negative_fraction(self):
        with self.assertRaises(ValueError):
            calculate(
                sensor_coverage_fraction=-0.1
            )

    def test_fraction_above_one(self):
        with self.assertRaises(ValueError):
            calculate(
                gapfilled_fraction=1.5
            )

    def test_boolean_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                sensor_coverage_fraction=True
            )

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                approved_parameter_fraction=math.nan
            )

    def test_negative_age_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                measurement_age_days=-1
            )

    def test_noninteger_age_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                measurement_age_days=1.5
            )

    def test_invalid_approved_fraction(self):
        with self.assertRaises(ValueError):
            calculate(
                approved_parameter_fraction=1.2
            )

    def test_no_production_claim(self):
        result = calculate()

        self.assertFalse(
            result["rubric_scientifically_approved"]
        )

        self.assertFalse(
            result["production_use_permitted"]
        )

        self.assertFalse(
            result["net_co2_removal_verified"]
        )

    def test_score_is_bounded(self):
        scenarios = [
            {},
            {
                "sensor_coverage_fraction": 0,
                "gapfilled_fraction": 1
            },
            {
                "sensor_coverage_fraction": 1,
                "gapfilled_fraction": 0,
                "measurement_age_days": 0,
                "approved_parameter_fraction": 1
            }
        ]

        for scenario in scenarios:
            with self.subTest(scenario=scenario):
                result = calculate(**scenario)

                score = result[
                    "demonstration_score_0_100"
                ]

                self.assertGreaterEqual(score, 0)
                self.assertLessEqual(score, 100)

    def test_json_saved(self):
        result = calculate()

        with tempfile.TemporaryDirectory() as temp:
            path = (
                Path(temp) / "quality.json"
            )

            saved = save_quality_score(
                result,
                path
            )

            self.assertTrue(saved.exists())

            with saved.open(
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            self.assertEqual(
                data["status"],
                "SYNTHETIC_RUBRIC_DEMONSTRATION"
            )

            self.assertIsNone(
                data["validated_quality_score_0_100"]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
