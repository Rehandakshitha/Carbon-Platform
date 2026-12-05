
import math
import unittest

from day12_carbon_losses import (
    calculate_living_biomass_accounting
)


BASE = {
    "start_co2_stock_kg": 100.0,
    "gross_co2_stock_change_kg": 50.0,
    "elapsed_years": 1.0,
    "losses_kg_co2": {
        "mortality": 5.0,
        "pruning": 4.0,
        "harvest": 8.0,
        "fire": 2.0
    },
    "provenance": "SYNTHETIC_TEST_ONLY"
}


def calculate(**changes):
    data = dict(BASE)
    data.update(changes)
    return calculate_living_biomass_accounting(
        **data
    )


class TestCarbonLosses(unittest.TestCase):

    def test_known_example(self):
        result = calculate()

        self.assertAlmostEqual(
            result["total_losses_kg_co2"],
            19.0
        )

        self.assertAlmostEqual(
            result["end_stock_after_losses_kg_co2"],
            131.0
        )

        self.assertAlmostEqual(
            result["stock_change_after_losses_kg_co2"],
            31.0
        )

    def test_zero_losses(self):
        losses = {
            name: 0.0
            for name in BASE["losses_kg_co2"]
        }

        result = calculate(
            losses_kg_co2=losses
        )

        self.assertEqual(
            result["stock_change_after_losses_kg_co2"],
            50.0
        )

    def test_negative_gross_change_allowed(self):
        result = calculate(
            gross_co2_stock_change_kg=-20.0
        )

        self.assertEqual(
            result["stock_change_after_losses_kg_co2"],
            -39.0
        )

    def test_negative_loss_rejected(self):
        losses = dict(BASE["losses_kg_co2"])
        losses["harvest"] = -5

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_missing_loss_type(self):
        losses = dict(BASE["losses_kg_co2"])
        del losses["fire"]

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_extra_loss_type(self):
        losses = dict(BASE["losses_kg_co2"])
        losses["unknown"] = 1

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_string_loss_rejected(self):
        losses = dict(BASE["losses_kg_co2"])
        losses["pruning"] = "4"

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_nan_rejected(self):
        losses = dict(BASE["losses_kg_co2"])
        losses["fire"] = math.nan

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_boolean_rejected(self):
        losses = dict(BASE["losses_kg_co2"])
        losses["fire"] = True

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_excessive_losses_rejected(self):
        losses = dict(BASE["losses_kg_co2"])
        losses["mortality"] = 200

        with self.assertRaises(ValueError):
            calculate(losses_kg_co2=losses)

    def test_zero_elapsed_years_rejected(self):
        with self.assertRaises(ValueError):
            calculate(elapsed_years=0)

    def test_negative_starting_stock(self):
        with self.assertRaises(ValueError):
            calculate(
                start_co2_stock_kg=-100
            )

    def test_wrong_provenance_rejected(self):
        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_DATA"
            )

    def test_negative_available_stock(self):
        with self.assertRaises(ValueError):
            calculate(
                gross_co2_stock_change_kg=-200
            )

    def test_two_year_annualization(self):
        result = calculate(
            elapsed_years=2.0
        )

        self.assertEqual(
            result[
                "annualized_stock_change_kg_co2_per_year"
            ],
            15.5
        )

    def test_no_net_removal_claim(self):
        result = calculate()

        self.assertFalse(
            result["net_removal_calculated"]
        )

        self.assertFalse(
            result["atmospheric_emissions_calculated"]
        )

        self.assertFalse(
            result["harvested_wood_products_tracked"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
