
import math
import unittest

from day11_growth_curve import (
    calculate_growth_biomass,
    calculate_growth_interval
)


PARAMETERS = {
    "max_agb_kg": 1000.0,
    "growth_rate_per_year": 0.10,
    "shape_parameter": 2.0
}


class TestGrowthCurve(unittest.TestCase):

    def test_zero_age(self):
        result = calculate_growth_biomass(
            age_years=0,
            **PARAMETERS
        )
        self.assertEqual(result, 0)

    def test_known_formula(self):
        result = calculate_growth_biomass(
            age_years=5,
            **PARAMETERS
        )

        expected = 1000 * (
            1 - math.exp(-0.1 * 5)
        )**2

        self.assertAlmostEqual(
            result, expected, places=8
        )

    def test_biomass_increases_with_age(self):
        young = calculate_growth_biomass(
            age_years=5,
            **PARAMETERS
        )
        older = calculate_growth_biomass(
            age_years=6,
            **PARAMETERS
        )
        self.assertGreater(older, young)

    def test_below_asymptotic_limit(self):
        result = calculate_growth_biomass(
            age_years=100,
            **PARAMETERS
        )
        self.assertLess(result, 1000)

    def test_negative_age_rejected(self):
        with self.assertRaises(ValueError):
            calculate_growth_biomass(
                age_years=-1,
                **PARAMETERS
            )

    def test_zero_growth_rate_rejected(self):
        params = dict(PARAMETERS)
        params["growth_rate_per_year"] = 0

        with self.assertRaises(ValueError):
            calculate_growth_biomass(
                age_years=5,
                **params
            )

    def test_invalid_shape_rejected(self):
        params = dict(PARAMETERS)
        params["shape_parameter"] = -2

        with self.assertRaises(ValueError):
            calculate_growth_biomass(
                age_years=5,
                **params
            )

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            calculate_growth_biomass(
                age_years=math.nan,
                **PARAMETERS
            )

    def test_interval_change(self):
        result = calculate_growth_interval(
            start_age_years=5,
            end_age_years=6,
            **PARAMETERS,
            root_to_shoot_ratio=0.20,
            carbon_fraction=0.47
        )

        self.assertAlmostEqual(
            result["co2_stock_change_kg"],
            100.82082757844984,
            places=6
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )

    def test_reversed_age_rejected(self):
        with self.assertRaises(ValueError):
            calculate_growth_interval(
                start_age_years=6,
                end_age_years=5,
                **PARAMETERS,
                root_to_shoot_ratio=0.20,
                carbon_fraction=0.47
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
