
import math
import unittest

from day11_tier1_model import (
    calculate_tier1_estimate
)


DEMO = {
    "species_name": "Mango",
    "age_class": "10-15 years",
    "tree_count": 20,
    "lower_factor": 10.0,
    "median_factor": 15.0,
    "upper_factor": 20.0,
    "factor_source": "SYNTHETIC_TEST_ONLY",
    "review_status": "candidate",
    "mode": "synthetic_demo"
}


class TestTier1Model(unittest.TestCase):

    def test_unapproved_production_blocked(self):
        result = calculate_tier1_estimate(
            species_name="Mango",
            age_class="10-15 years",
            tree_count=20
        )
        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_synthetic_calculation(self):
        result = calculate_tier1_estimate(
            **DEMO
        )
        self.assertEqual(
            result["lower_kg_co2_per_year"],
            200
        )
        self.assertEqual(
            result["median_kg_co2_per_year"],
            300
        )
        self.assertEqual(
            result["upper_kg_co2_per_year"],
            400
        )

    def test_missing_factor_blocked(self):
        data = dict(DEMO)
        data["median_factor"] = None
        result = calculate_tier1_estimate(
            **data
        )
        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_missing_provenance_blocked(self):
        data = dict(DEMO)
        data["factor_source"] = None
        result = calculate_tier1_estimate(
            **data
        )
        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_invalid_factor_order(self):
        data = dict(DEMO)
        data["lower_factor"] = 30

        with self.assertRaises(ValueError):
            calculate_tier1_estimate(**data)

    def test_negative_factor_rejected(self):
        data = dict(DEMO)
        data["median_factor"] = -10

        with self.assertRaises(ValueError):
            calculate_tier1_estimate(**data)

    def test_nonfinite_factor_rejected(self):
        data = dict(DEMO)
        data["median_factor"] = math.nan

        with self.assertRaises(ValueError):
            calculate_tier1_estimate(**data)

    def test_invalid_tree_count_rejected(self):
        data = dict(DEMO)
        data["tree_count"] = -5

        with self.assertRaises(ValueError):
            calculate_tier1_estimate(**data)

    def test_synthetic_not_net_removal(self):
        result = calculate_tier1_estimate(
            **DEMO
        )
        self.assertFalse(
            result["net_removal_calculated"]
        )
        self.assertFalse(
            result["statistical_interval_validated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
