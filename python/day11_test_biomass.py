
import math
import unittest

from day11_biomass_model import (
    calculate_agb_chave2014
)


class TestBiomassModel(unittest.TestCase):

    def test_known_example(self):

        result = calculate_agb_chave2014(
            wood_density_g_cm3=0.60,
            dbh_cm=30,
            height_m=12
        )

        self.assertAlmostEqual(
            result,
            353.2744833716337,
            places=6
        )

    def test_larger_diameter(self):

        smaller = calculate_agb_chave2014(
            wood_density_g_cm3=0.60,
            dbh_cm=20,
            height_m=12
        )

        larger = calculate_agb_chave2014(
            wood_density_g_cm3=0.60,
            dbh_cm=30,
            height_m=12
        )

        self.assertGreater(larger, smaller)

    def test_zero_diameter_rejected(self):

        with self.assertRaises(ValueError):

            calculate_agb_chave2014(
                wood_density_g_cm3=0.60,
                dbh_cm=0,
                height_m=12
            )

    def test_negative_height_rejected(self):

        with self.assertRaises(ValueError):

            calculate_agb_chave2014(
                wood_density_g_cm3=0.60,
                dbh_cm=30,
                height_m=-12
            )

    def test_missing_density_rejected(self):

        with self.assertRaises(ValueError):

            calculate_agb_chave2014(
                wood_density_g_cm3=None,
                dbh_cm=30,
                height_m=12
            )

    def test_nan_rejected(self):

        with self.assertRaises(ValueError):

            calculate_agb_chave2014(
                wood_density_g_cm3=math.nan,
                dbh_cm=30,
                height_m=12
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
