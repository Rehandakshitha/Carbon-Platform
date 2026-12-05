
import math
import unittest

from day13_biomass_allocation import (
    calculate_npp_allocation
)


BASE = {
    "daily_npp_g_c_m2": 2.2032,
    "vegetation_area_m2": 10.0,
    "duration_days": 365,
    "allocation_fractions": {
        "wood": 0.40,
        "foliage": 0.35,
        "roots": 0.25
    },
    "provenance": "SYNTHETIC_TEST_ONLY"
}


def calculate(**changes):

    data = dict(BASE)
    data.update(changes)

    return calculate_npp_allocation(**data)


class TestBiomassAllocation(unittest.TestCase):

    def test_total_carbon(self):

        result = calculate()

        self.assertAlmostEqual(
            result["total_npp_carbon_kg_c"],
            8.04168,
            places=6
        )

    def test_wood_allocation(self):

        result = calculate()

        self.assertAlmostEqual(
            result["wood_carbon_kg_c"],
            3.216672,
            places=6
        )

    def test_carbon_mass_balance(self):

        result = calculate()

        self.assertAlmostEqual(
            result["allocated_total_kg_c"],
            result["total_npp_carbon_kg_c"],
            places=6
        )

    def test_co2_mass_conversion(self):

        result = calculate()

        self.assertAlmostEqual(
            result[
                "wood_co2_mass_equivalent_kg"
            ],
            11.794464,
            places=6
        )

    def test_zero_npp(self):

        result = calculate(
            daily_npp_g_c_m2=0
        )

        self.assertEqual(
            result["total_npp_carbon_kg_c"],
            0
        )

    def test_zero_wood_fraction(self):

        fractions = {
            "wood": 0.0,
            "foliage": 0.75,
            "roots": 0.25
        }

        result = calculate(
            allocation_fractions=fractions
        )

        self.assertEqual(
            result["wood_carbon_kg_c"],
            0
        )

    def test_invalid_area(self):

        with self.assertRaises(ValueError):
            calculate(
                vegetation_area_m2=0
            )

    def test_negative_npp_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                daily_npp_g_c_m2=-1
            )

    def test_invalid_duration(self):

        for duration in (0, -1, True):

            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    calculate(
                        duration_days=duration
                    )

    def test_fractions_not_sum_one(self):

        fractions = {
            "wood": 0.50,
            "foliage": 0.35,
            "roots": 0.25
        }

        with self.assertRaises(ValueError):
            calculate(
                allocation_fractions=fractions
            )

    def test_missing_allocation_pool(self):

        fractions = {
            "wood": 0.40,
            "foliage": 0.60
        }

        with self.assertRaises(ValueError):
            calculate(
                allocation_fractions=fractions
            )

    def test_nonfinite_fraction_rejected(self):

        fractions = {
            "wood": math.nan,
            "foliage": 0.35,
            "roots": 0.25
        }

        with self.assertRaises(ValueError):
            calculate(
                allocation_fractions=fractions
            )

    def test_invalid_provenance_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_no_stock_or_removal_claim(self):

        result = calculate()

        self.assertFalse(
            result[
                "retained_stock_change_calculated"
            ]
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )

        self.assertFalse(
            result["scientifically_approved"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
