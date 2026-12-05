
import math
import unittest

from day12_environmental_modifiers import (
    calculate_environmental_modifier
)


FACTORS = {
    "light": 0.95,
    "temperature": 1.00,
    "water": 0.85,
    "soil": 0.90,
    "stress": 0.90
}


def calculate(factors):
    return calculate_environmental_modifier(
        factors=factors,
        provenance="SYNTHETIC_TEST_ONLY"
    )


class TestEnvironmentalModifiers(unittest.TestCase):

    def test_known_example(self):
        result = calculate(FACTORS)

        self.assertAlmostEqual(
            result["combined_modifier"],
            0.654075
        )

    def test_neutral_conditions(self):
        factors = {
            name: 1.0
            for name in FACTORS
        }

        result = calculate(factors)

        self.assertEqual(
            result["combined_modifier"],
            1.0
        )

    def test_zero_factor(self):
        factors = dict(FACTORS)
        factors["stress"] = 0

        result = calculate(factors)

        self.assertEqual(
            result["combined_modifier"],
            0
        )

    def test_negative_factor_rejected(self):
        factors = dict(FACTORS)
        factors["water"] = -0.2

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_upper_limit_rejected(self):
        factors = dict(FACTORS)
        factors["light"] = 1.5

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_missing_factor_rejected(self):
        factors = dict(FACTORS)
        del factors["soil"]

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_extra_factor_rejected(self):
        factors = dict(FACTORS)
        factors["unknown"] = 1.0

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_nan_rejected(self):
        factors = dict(FACTORS)
        factors["water"] = math.nan

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_infinite_rejected(self):
        factors = dict(FACTORS)
        factors["water"] = math.inf

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_boolean_rejected(self):
        factors = dict(FACTORS)
        factors["soil"] = True

        with self.assertRaises(ValueError):
            calculate(factors)

    def test_unapproved_provenance_rejected(self):
        with self.assertRaises(ValueError):
            calculate_environmental_modifier(
                factors=FACTORS,
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_no_net_removal_claim(self):
        result = calculate(FACTORS)

        self.assertFalse(
            result["calibrated"]
        )

        self.assertFalse(
            result["scientifically_approved"]
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
