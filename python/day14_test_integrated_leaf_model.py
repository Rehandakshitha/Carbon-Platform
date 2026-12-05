
import math
import unittest

from day14_integrated_leaf_model import (
    calculate_coupled_leaf
)


def calculate(**changes):
    return calculate_coupled_leaf(**changes)


class TestIntegratedLeafModel(unittest.TestCase):

    def test_convergence(self):
        result = calculate()
        self.assertTrue(
            result["coupling_converged"]
        )

    def test_known_ci(self):
        result = calculate()
        self.assertAlmostEqual(
            result["ci_umol_mol"],
            314.203285,
            places=5
        )

    def test_known_assimilation(self):
        result = calculate()
        self.assertAlmostEqual(
            result["net_assimilation_umol_m2_s"],
            19.330042,
            places=5
        )

    def test_co2_mass_balance(self):
        result = calculate()
        self.assertAlmostEqual(
            result["net_assimilation_umol_m2_s"],
            result["co2_supply_umol_m2_s"],
            places=6
        )

    def test_small_residual(self):
        result = calculate()
        self.assertLess(
            abs(
                result[
                    "balance_residual_umol_m2_s"
                ]
            ),
            1e-7
        )

    def test_internal_co2_below_surface(self):
        result = calculate()
        self.assertGreater(
            result["ci_umol_mol"], 0
        )
        self.assertLess(
            result["ci_umol_mol"],
            result["co2_surface_umol_mol"]
        )

    def test_anatomical_limit_applied(self):
        result = calculate()
        self.assertTrue(
            result["gmax_limited"]
        )
        self.assertAlmostEqual(
            result["effective_gsw_mol_m2_s"],
            result["gmax_mol_m2_s"]
        )

    def test_effective_conductance_not_above_gmax(self):
        result = calculate()
        self.assertLessEqual(
            result["effective_gsw_mol_m2_s"],
            result["gmax_mol_m2_s"]
        )

    def test_low_light(self):
        low = calculate(ppfd_umol_m2_s=100)
        high = calculate(ppfd_umol_m2_s=1200)
        self.assertLess(
            low["net_assimilation_umol_m2_s"],
            high["net_assimilation_umol_m2_s"]
        )

    def test_high_vpd_reduces_assimilation(self):
        low = calculate(leaf_vpd_kpa=1.5)
        high = calculate(leaf_vpd_kpa=3.0)
        self.assertLess(
            high["net_assimilation_umol_m2_s"],
            low["net_assimilation_umol_m2_s"]
        )

    def test_stronger_anatomical_constraint(self):
        restricted = calculate(
            stomatal_density_per_mm2=100
        )
        standard = calculate(
            stomatal_density_per_mm2=200
        )

        self.assertLess(
            restricted["net_assimilation_umol_m2_s"],
            standard["net_assimilation_umol_m2_s"]
        )

    def test_darkness_handled(self):
        result = calculate(
            ppfd_umol_m2_s=0
        )
        self.assertEqual(
            result["status"],
            "NO_POSITIVE_NET_ASSIMILATION"
        )
        self.assertFalse(
            result["coupling_converged"]
        )

    def test_negative_vpd_rejected(self):
        with self.assertRaises(ValueError):
            calculate(leaf_vpd_kpa=-1)

    def test_zero_co2_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                co2_surface_umol_mol=0
            )

    def test_invalid_gmax_below_g0(self):
        with self.assertRaises(ValueError):
            calculate(
                stomatal_density_per_mm2=0
            )

    def test_nonfinite_input_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                ppfd_umol_m2_s=math.nan
            )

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
        self.assertFalse(
            result["annual_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
