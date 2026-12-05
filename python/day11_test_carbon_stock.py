
import math
import unittest

from day11_carbon_stock import (
    calculate_carbon_stock
)


class TestCarbonStock(unittest.TestCase):

    def test_known_arithmetic_example(self):

        result = calculate_carbon_stock(
            agb_kg=100,
            root_to_shoot_ratio=0.20,
            carbon_fraction=0.47
        )

        self.assertAlmostEqual(
            result["bgb_kg"], 20
        )

        self.assertAlmostEqual(
            result["total_biomass_kg"], 120
        )

        self.assertAlmostEqual(
            result["carbon_stock_kg_c"], 56.4
        )

        self.assertAlmostEqual(
            result[
                "co2_stock_equivalent_kg_co2"
            ],
            206.8
        )

    def test_zero_biomass(self):

        result = calculate_carbon_stock(
            agb_kg=0,
            root_to_shoot_ratio=0.20,
            carbon_fraction=0.47
        )

        self.assertEqual(
            result["carbon_stock_kg_c"], 0
        )

    def test_negative_biomass_rejected(self):

        with self.assertRaises(ValueError):
            calculate_carbon_stock(
                agb_kg=-100,
                root_to_shoot_ratio=0.20,
                carbon_fraction=0.47
            )

    def test_negative_root_ratio_rejected(self):

        with self.assertRaises(ValueError):
            calculate_carbon_stock(
                agb_kg=100,
                root_to_shoot_ratio=-0.20,
                carbon_fraction=0.47
            )

    def test_invalid_carbon_fraction(self):

        for fraction in [0, -0.2, 1.5]:

            with self.subTest(fraction=fraction):

                with self.assertRaises(ValueError):
                    calculate_carbon_stock(
                        agb_kg=100,
                        root_to_shoot_ratio=0.20,
                        carbon_fraction=fraction
                    )

    def test_nonfinite_inputs_rejected(self):

        for invalid in [
            math.nan,
            math.inf
        ]:

            with self.subTest(value=invalid):

                with self.assertRaises(ValueError):
                    calculate_carbon_stock(
                        agb_kg=100,
                        root_to_shoot_ratio=invalid,
                        carbon_fraction=0.47
                    )

    def test_boolean_rejected(self):

        with self.assertRaises(ValueError):
            calculate_carbon_stock(
                agb_kg=True,
                root_to_shoot_ratio=0.20,
                carbon_fraction=0.47
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
