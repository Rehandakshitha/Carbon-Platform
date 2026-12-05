
import math
import unittest

from day14_anatomical_gmax import (
    calculate_anatomical_gmax,
    compare_medlyn_to_gmax
)

from day14_medlyn_stomatal import (
    calculate_medlyn_conductance
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"


BASE = {
    "stomatal_density_per_mm2": 200,
    "max_pore_area_um2": 20,
    "pore_depth_um": 10,
    "provenance": SYNTHETIC
}


def anatomy(**changes):
    inputs = dict(BASE)
    inputs.update(changes)

    return calculate_anatomical_gmax(**inputs)


def medlyn(assimilation=10):
    return calculate_medlyn_conductance(
        net_assimilation_umol_m2_s=assimilation,
        co2_surface_umol_mol=420,
        leaf_vpd_kpa=1.5,
        g0_mol_h2o_m2_s=0.01,
        g1_sqrt_kpa=4,
        provenance=SYNTHETIC
    )


class TestAnatomicalGmax(unittest.TestCase):

    def test_known_example(self):
        result = anatomy()

        self.assertAlmostEqual(
            result["gmax_water_mol_m2_s"],
            0.29233485158043965,
            places=10
        )

    def test_mmol_conversion(self):
        result = anatomy()

        self.assertAlmostEqual(
            result["gmax_water_mmol_m2_s"],
            result["gmax_water_mol_m2_s"] * 1000
        )

    def test_co2_conversion(self):
        result = anatomy()

        self.assertAlmostEqual(
            result["gmax_co2_mol_m2_s"],
            result["gmax_water_mol_m2_s"] / 1.6
        )

    def test_density_doubles_conductance(self):
        low = anatomy(
            stomatal_density_per_mm2=100
        )

        high = anatomy(
            stomatal_density_per_mm2=200
        )

        self.assertAlmostEqual(
            high["gmax_water_mol_m2_s"],
            2 * low["gmax_water_mol_m2_s"]
        )

    def test_larger_pore_area(self):
        small = anatomy(
            max_pore_area_um2=10
        )

        large = anatomy(
            max_pore_area_um2=40
        )

        self.assertGreater(
            large["gmax_water_mol_m2_s"],
            small["gmax_water_mol_m2_s"]
        )

    def test_deeper_pores(self):
        shallow = anatomy(
            pore_depth_um=5
        )

        deep = anatomy(
            pore_depth_um=20
        )

        self.assertGreater(
            shallow["gmax_water_mol_m2_s"],
            deep["gmax_water_mol_m2_s"]
        )

    def test_zero_density(self):
        result = anatomy(
            stomatal_density_per_mm2=0
        )

        self.assertEqual(
            result["gmax_water_mol_m2_s"],
            0
        )

    def test_invalid_area(self):
        with self.assertRaises(ValueError):
            anatomy(max_pore_area_um2=0)

    def test_invalid_depth(self):
        with self.assertRaises(ValueError):
            anatomy(pore_depth_um=-5)

    def test_negative_density(self):
        with self.assertRaises(ValueError):
            anatomy(
                stomatal_density_per_mm2=-100
            )

    def test_nonfinite_rejected(self):
        for value in (math.nan, math.inf):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    anatomy(pore_depth_um=value)

    def test_boolean_rejected(self):
        with self.assertRaises(ValueError):
            anatomy(
                stomatal_density_per_mm2=True
            )

    def test_impossible_pore_fraction(self):
        with self.assertRaises(ValueError):
            anatomy(
                stomatal_density_per_mm2=100000,
                max_pore_area_um2=100
            )

    def test_invalid_provenance(self):
        with self.assertRaises(ValueError):
            anatomy(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_medlyn_within_limit(self):
        result = compare_medlyn_to_gmax(
            medlyn_result=medlyn(),
            anatomical_result=anatomy()
        )

        self.assertEqual(
            result["status"],
            "WITHIN_ANATOMICAL_LIMIT"
        )

        self.assertFalse(
            result["exceeds_limit"]
        )

    def test_medlyn_exceeds_limit(self):
        result = compare_medlyn_to_gmax(
            medlyn_result=medlyn(
                assimilation=30
            ),
            anatomical_result=anatomy()
        )

        self.assertEqual(
            result["status"],
            "EXCEEDS_ANATOMICAL_LIMIT"
        )

        self.assertFalse(
            result["automatically_capped"]
        )

    def test_scientific_status(self):
        result = anatomy()

        self.assertFalse(
            result["scientifically_approved"]
        )

        self.assertFalse(result["calibrated"])
        self.assertFalse(result["fvcb_coupled"])
        self.assertFalse(
            result["net_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
