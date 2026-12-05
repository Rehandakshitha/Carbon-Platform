
import unittest

from day12_site_adjusted_growth import (
    calculate_site_adjusted_growth
)


BASE = {
    "start_age_years": 5,
    "end_age_years": 6,
    "max_agb_kg": 1000.0,
    "growth_rate_per_year": 0.10,
    "shape_parameter": 2.0,
    "root_to_shoot_ratio": 0.20,
    "carbon_fraction": 0.47,
    "factors": {
        "light": 0.95,
        "temperature": 1.00,
        "water": 0.85,
        "soil": 0.90,
        "stress": 0.90
    },
    "growth_parameters_provenance": (
        "SYNTHETIC_TEST_ONLY"
    ),
    "factor_provenance": (
        "SYNTHETIC_TEST_ONLY"
    )
}


def run_model(**changes):
    data = dict(BASE)
    data.update(changes)
    return calculate_site_adjusted_growth(**data)


class TestSiteAdjustedGrowth(unittest.TestCase):

    def test_known_example(self):
        result = run_model()

        self.assertAlmostEqual(
            result["adjusted_co2_change_kg"],
            65.94438279837459,
            places=6
        )

    def test_known_combined_modifier(self):
        result = run_model()

        self.assertAlmostEqual(
            result["environmental_modifier"],
            0.654075,
            places=6
        )

    def test_neutral_environment(self):
        factors = {
            name: 1.0
            for name in BASE["factors"]
        }

        result = run_model(factors=factors)

        self.assertAlmostEqual(
            result["adjusted_co2_change_kg"],
            result["baseline_co2_change_kg"],
            places=6
        )

    def test_zero_growth_modifier(self):
        factors = dict(BASE["factors"])
        factors["water"] = 0.0

        result = run_model(factors=factors)

        self.assertAlmostEqual(
            result["adjusted_agb_change_kg"],
            0,
            places=6
        )

        self.assertAlmostEqual(
            result["adjusted_co2_change_kg"],
            0,
            places=6
        )

    def test_starting_biomass_preserved(self):
        result = run_model()

        self.assertAlmostEqual(
            result["start_agb_kg"],
            154.81812174617548,
            places=6
        )

    def test_adjusted_growth_below_baseline(self):
        result = run_model()

        self.assertLess(
            result["adjusted_agb_change_kg"],
            result["potential_agb_change_kg"]
        )

    def test_invalid_factor_rejected(self):
        factors = dict(BASE["factors"])
        factors["water"] = -0.5

        with self.assertRaises(ValueError):
            run_model(factors=factors)

    def test_missing_factor_rejected(self):
        factors = dict(BASE["factors"])
        del factors["soil"]

        with self.assertRaises(ValueError):
            run_model(factors=factors)

    def test_reversed_age_rejected(self):
        with self.assertRaises(ValueError):
            run_model(
                start_age_years=6,
                end_age_years=5
            )

    def test_unapproved_growth_provenance(self):
        with self.assertRaises(ValueError):
            run_model(
                growth_parameters_provenance=(
                    "UNVERIFIED_REAL_DATA"
                )
            )

    def test_unapproved_factor_provenance(self):
        with self.assertRaises(ValueError):
            run_model(
                factor_provenance=(
                    "UNVERIFIED_REAL_DATA"
                )
            )

    def test_not_net_removal(self):
        result = run_model()

        self.assertFalse(
            result["net_removal_calculated"]
        )

        self.assertFalse(
            result["calibrated"]
        )

        self.assertFalse(
            result["scientifically_approved"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
