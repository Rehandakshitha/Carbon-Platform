
import math
import unittest

from day13_lue_gpp import (
    calculate_lue_gpp
)


BASE = {
    "par_mj_m2_day": 8.0,
    "fapar": 0.60,
    "epsilon_max_g_c_per_mj_apar": 1.20,
    "temperature_scalar": 0.90,
    "water_scalar": 0.85,
    "provenance": "SYNTHETIC_TEST_ONLY"
}


def calculate(**changes):

    data = dict(BASE)
    data.update(changes)

    return calculate_lue_gpp(**data)


class TestLUEGPP(unittest.TestCase):

    def test_known_example(self):

        result = calculate()

        self.assertAlmostEqual(
            result["apar_mj_m2_day"],
            4.8
        )

        self.assertAlmostEqual(
            result["gpp_g_c_m2_day"],
            4.4064
        )

    def test_effective_efficiency(self):

        result = calculate()

        self.assertAlmostEqual(
            result[
                "effective_epsilon_g_c_per_mj_apar"
            ],
            0.918
        )

    def test_zero_par(self):

        result = calculate(
            par_mj_m2_day=0
        )

        self.assertEqual(
            result["gpp_g_c_m2_day"],
            0
        )

    def test_zero_fapar(self):

        result = calculate(
            fapar=0
        )

        self.assertEqual(
            result["gpp_g_c_m2_day"],
            0
        )

    def test_neutral_scalars(self):

        result = calculate(
            temperature_scalar=1,
            water_scalar=1
        )

        self.assertAlmostEqual(
            result["gpp_g_c_m2_day"],
            5.76
        )

    def test_negative_par_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                par_mj_m2_day=-1
            )

    def test_fapar_above_one_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                fapar=1.5
            )

    def test_invalid_water_scalar(self):

        with self.assertRaises(ValueError):
            calculate(
                water_scalar=1.5
            )

    def test_zero_efficiency_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                epsilon_max_g_c_per_mj_apar=0
            )

    def test_nonfinite_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                par_mj_m2_day=math.nan
            )

        with self.assertRaises(ValueError):
            calculate(
                par_mj_m2_day=math.inf
            )

    def test_boolean_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                fapar=True
            )

    def test_unverified_provenance_rejected(self):

        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_no_npp_or_net_removal_claim(self):

        result = calculate()

        self.assertFalse(
            result["npp_calculated"]
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )

        self.assertFalse(
            result["scientifically_approved"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
