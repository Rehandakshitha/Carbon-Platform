
import math
import unittest

from day14_medlyn_stomatal import (
    calculate_medlyn_conductance
)


BASE = {
    "net_assimilation_umol_m2_s": 10.0,
    "co2_surface_umol_mol": 420.0,
    "leaf_vpd_kpa": 1.5,
    "g0_mol_h2o_m2_s": 0.01,
    "g1_sqrt_kpa": 4.0,
    "provenance": "SYNTHETIC_TEST_ONLY"
}


def calculate(**changes):
    values = dict(BASE)
    values.update(changes)
    return calculate_medlyn_conductance(**values)


class TestMedlynModel(unittest.TestCase):

    def test_known_example(self):
        result = calculate()

        self.assertAlmostEqual(
            result["gsw_mol_h2o_m2_s"],
            0.1725137647127964,
            places=10
        )

    def test_higher_vpd_reduces_conductance(self):
        low = calculate(leaf_vpd_kpa=0.5)
        high = calculate(leaf_vpd_kpa=3.0)

        self.assertGreater(
            low["gsw_mol_h2o_m2_s"],
            high["gsw_mol_h2o_m2_s"]
        )

    def test_higher_assimilation(self):
        low = calculate(
            net_assimilation_umol_m2_s=5
        )
        high = calculate(
            net_assimilation_umol_m2_s=15
        )

        self.assertGreater(
            high["gsw_mol_h2o_m2_s"],
            low["gsw_mol_h2o_m2_s"]
        )

    def test_higher_co2(self):
        low_co2 = calculate(
            co2_surface_umol_mol=350
        )
        high_co2 = calculate(
            co2_surface_umol_mol=600
        )

        self.assertGreater(
            low_co2["gsw_mol_h2o_m2_s"],
            high_co2["gsw_mol_h2o_m2_s"]
        )

    def test_zero_assimilation(self):
        result = calculate(
            net_assimilation_umol_m2_s=0
        )

        self.assertAlmostEqual(
            result["gsw_mol_h2o_m2_s"],
            0.01
        )

    def test_zero_g1(self):
        result = calculate(
            g1_sqrt_kpa=0
        )

        expected = 0.01 + 1.6 * 10 / 420

        self.assertAlmostEqual(
            result["gsw_mol_h2o_m2_s"],
            expected
        )

    def test_zero_vpd_rejected(self):
        with self.assertRaises(ValueError):
            calculate(leaf_vpd_kpa=0)

    def test_negative_vpd_rejected(self):
        with self.assertRaises(ValueError):
            calculate(leaf_vpd_kpa=-1)

    def test_zero_co2_rejected(self):
        with self.assertRaises(ValueError):
            calculate(co2_surface_umol_mol=0)

    def test_negative_assimilation_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                net_assimilation_umol_m2_s=-5
            )

    def test_negative_g0_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                g0_mol_h2o_m2_s=-0.01
            )

    def test_negative_g1_rejected(self):
        with self.assertRaises(ValueError):
            calculate(g1_sqrt_kpa=-2)

    def test_nonfinite_input_rejected(self):
        for invalid in (math.nan, math.inf):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    calculate(leaf_vpd_kpa=invalid)

    def test_boolean_rejected(self):
        with self.assertRaises(ValueError):
            calculate(co2_surface_umol_mol=True)

    def test_invalid_provenance(self):
        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_scientific_status(self):
        result = calculate()

        self.assertFalse(
            result["scientifically_approved"]
        )
        self.assertFalse(result["calibrated"])
        self.assertFalse(result["gmax_applied"])
        self.assertFalse(result["fvcb_coupled"])
        self.assertFalse(
            result["net_co2_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
