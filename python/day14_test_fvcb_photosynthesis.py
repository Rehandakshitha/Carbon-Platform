
import math
import unittest

from day14_fvcb_photosynthesis import (
    calculate_fvcb_photosynthesis
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

BASE = {
    "ci_umol_mol": 280.0,
    "ppfd_umol_photons_m2_s": 1200.0,
    "vcmax_umol_co2_m2_s": 80.0,
    "jmax_umol_electrons_m2_s": 150.0,
    "quantum_yield_electrons_per_photon": 0.24,
    "curvature_theta": 0.70,
    "gamma_star_umol_mol": 42.75,
    "kc_umol_mol": 404.9,
    "ko_umol_mol": 278400.0,
    "oxygen_umol_mol": 210000.0,
    "rd_umol_co2_m2_s": 1.5,
    "provenance": SYNTHETIC
}


def calculate(**changes):
    values = dict(BASE)
    values.update(changes)
    return calculate_fvcb_photosynthesis(**values)


class TestFvCBPhotosynthesis(unittest.TestCase):

    def test_known_net_assimilation(self):
        result = calculate()

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"],
            17.665517250384433,
            places=8
        )

    def test_electron_transport(self):
        result = calculate()

        self.assertAlmostEqual(
            result[
                "electron_transport_umol_electrons_m2_s"
            ],
            122.6853622942818,
            places=8
        )

    def test_rubisco_rate(self):
        result = calculate()

        self.assertAlmostEqual(
            result["ac_umol_co2_m2_s"],
            19.165517250384433,
            places=8
        )

    def test_electron_limited_rate(self):
        result = calculate()

        self.assertAlmostEqual(
            result["aj_umol_co2_m2_s"],
            19.90909863496468,
            places=8
        )

    def test_rubisco_limitation(self):
        result = calculate()

        self.assertEqual(
            result["limiting_process"],
            "RUBISCO"
        )

    def test_low_light_limitation(self):
        result = calculate(
            ppfd_umol_photons_m2_s=100
        )

        self.assertEqual(
            result["limiting_process"],
            "ELECTRON_TRANSPORT"
        )

    def test_more_light_increases_assimilation(self):
        low = calculate(
            ppfd_umol_photons_m2_s=100
        )

        high = calculate(
            ppfd_umol_photons_m2_s=1200
        )

        self.assertGreater(
            high["net_assimilation_umol_co2_m2_s"],
            low["net_assimilation_umol_co2_m2_s"]
        )

    def test_darkness(self):
        result = calculate(
            ppfd_umol_photons_m2_s=0
        )

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"],
            -1.5
        )

    def test_no_dark_respiration(self):
        result = calculate(
            ppfd_umol_photons_m2_s=0,
            rd_umol_co2_m2_s=0
        )

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"],
            0
        )

    def test_compensation_point(self):
        result = calculate(
            ci_umol_mol=42.75
        )

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"],
            -1.5
        )

    def test_increasing_co2(self):
        low = calculate(ci_umol_mol=280)
        high = calculate(ci_umol_mol=400)

        self.assertGreater(
            high["net_assimilation_umol_co2_m2_s"],
            low["net_assimilation_umol_co2_m2_s"]
        )

    def test_zero_vcmax(self):
        result = calculate(
            vcmax_umol_co2_m2_s=0
        )

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"],
            -1.5
        )

    def test_zero_jmax(self):
        result = calculate(
            jmax_umol_electrons_m2_s=0
        )

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"],
            -1.5
        )

    def test_negative_light_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                ppfd_umol_photons_m2_s=-100
            )

    def test_negative_ci_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                ci_umol_mol=-10
            )

    def test_zero_theta_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                curvature_theta=0
            )

    def test_theta_above_one_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                curvature_theta=1.2
            )

    def test_invalid_quantum_yield(self):
        with self.assertRaises(ValueError):
            calculate(
                quantum_yield_electrons_per_photon=1.5
            )

    def test_nonfinite_rejected(self):
        for value in (math.nan, math.inf):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    calculate(
                        ci_umol_mol=value
                    )

    def test_boolean_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                vcmax_umol_co2_m2_s=True
            )

    def test_invalid_provenance(self):
        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_respiration_subtracted_once(self):
        result = calculate()

        self.assertAlmostEqual(
            result["net_assimilation_umol_co2_m2_s"]
            + result["rd_umol_co2_m2_s"],
            result[
                "gross_assimilation_umol_co2_m2_s"
            ]
        )

    def test_scientific_status(self):
        result = calculate()

        self.assertFalse(
            result["scientifically_approved"]
        )
        self.assertFalse(result["calibrated"])
        self.assertFalse(result["medlyn_coupled"])
        self.assertFalse(result["gmax_applied"])
        self.assertFalse(
            result["annual_net_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
