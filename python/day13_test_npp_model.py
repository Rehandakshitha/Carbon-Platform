
import math
import unittest

from day13_npp_model import (
    calculate_npp_from_gpp
)


BASE = {
    "gpp_g_c_m2_day": 4.4064,
    "carbon_use_efficiency": 0.50,
    "provenance": "SYNTHETIC_TEST_ONLY"
}


def calculate(**changes):

    data = dict(BASE)
    data.update(changes)

    return calculate_npp_from_gpp(**data)


class TestNPPModel(unittest.TestCase):

    def test_known_example(self):

        result = calculate()

        self.assertAlmostEqual(
            result["npp_g_c_m2_day"],
            2.2032
        )

    def test_respiration(self):

        result = calculate()

        self.assertAlmostEqual(
            result[
                "autotrophic_respiration_g_c_m2_day"
            ],
            2.2032
        )

    def test_carbon_balance(self):

        result = calculate()

        total = (
            result["npp_g_c_m2_day"]
            + result[
                "autotrophic_respiration_g_c_m2_day"
            ]
        )

        self.assertAlmostEqual(
            total,
            result["gpp_g_c_m2_day"]
        )

    def test_unit_conversion(self):

        result = calculate()

        self.assertAlmostEqual(
            result["npp_kg_c_m2_day"],
            0.0022032
        )

    def test_zero_gpp(self):

        result = calculate(
            gpp_g_c_m2_day=0
        )

        self.assertEqual(
            result["npp_g_c_m2_day"],
            0
        )

    def test_zero_cue(self):

        result = calculate(
            carbon_use_efficiency=0
        )

        self.assertEqual(
            result["npp_g_c_m2_day"],
            0
        )

    def test_full_cue(self):

        result = calculate(
            carbon_use_efficiency=1
        )

        self.assertAlmostEqual(
            result["npp_g_c_m2_day"],
            result["gpp_g_c_m2_day"]
        )

    def test_negative_gpp_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                gpp_g_c_m2_day=-5
            )

    def test_cue_above_one_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                carbon_use_efficiency=1.5
            )

    def test_negative_cue_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                carbon_use_efficiency=-0.2
            )

    def test_nonfinite_input_rejected(self):

        for invalid in (math.nan, math.inf):

            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    calculate(
                        gpp_g_c_m2_day=invalid
                    )

    def test_boolean_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                carbon_use_efficiency=True
            )

    def test_provenance_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_scientific_status(self):

        result = calculate()

        self.assertFalse(
            result["scientifically_approved"]
        )

        self.assertFalse(
            result["calibrated"]
        )

        self.assertFalse(
            result["annual_biomass_calculated"]
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
