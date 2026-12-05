
import unittest

from day11_annual_stock_change import (
    calculate_annual_stock_change
)


# Shared hypothetical parameters
BASE = {
    "previous_date": "2025-11-18",
    "current_date": "2026-11-18",
    "previous_dbh_cm": 29.0,
    "previous_height_m": 11.8,
    "current_dbh_cm": 30.0,
    "current_height_m": 12.0,
    "wood_density_g_cm3": 0.60,
    "root_to_shoot_ratio": 0.20,
    "carbon_fraction": 0.47
}


class TestAnnualStockChange(unittest.TestCase):

    def test_known_arithmetic_example(self):

        result = calculate_annual_stock_change(
            **BASE
        )

        self.assertAlmostEqual(
            result["stock_change_kg"],
            57.9064474184479,
            places=5
        )

        self.assertAlmostEqual(
            result[
                "annualized_stock_change_kg_co2_per_year"
            ],
            57.9461093687345,
            places=5
        )

    def test_stock_increases(self):

        result = calculate_annual_stock_change(
            **BASE
        )

        self.assertGreater(
            result["stock_change_kg"],
            0
        )

    def test_unchanged_tree(self):

        data = dict(BASE)

        data["current_dbh_cm"] = 29.0
        data["current_height_m"] = 11.8

        result = calculate_annual_stock_change(
            **data
        )

        self.assertAlmostEqual(
            result["stock_change_kg"],
            0
        )

    def test_stock_decrease_allowed(self):

        data = dict(BASE)

        data["current_dbh_cm"] = 28.0
        data["current_height_m"] = 11.5

        result = calculate_annual_stock_change(
            **data
        )

        self.assertLess(
            result["stock_change_kg"],
            0
        )

    def test_same_date_rejected(self):

        data = dict(BASE)

        data["current_date"] = (
            data["previous_date"]
        )

        with self.assertRaises(ValueError):
            calculate_annual_stock_change(
                **data
            )

    def test_reversed_dates_rejected(self):

        data = dict(BASE)

        data["current_date"] = "2024-11-18"

        with self.assertRaises(ValueError):
            calculate_annual_stock_change(
                **data
            )

    def test_invalid_date_rejected(self):

        data = dict(BASE)

        data["current_date"] = "2026-02-30"

        with self.assertRaises(ValueError):
            calculate_annual_stock_change(
                **data
            )

    def test_invalid_dbh_rejected(self):

        data = dict(BASE)

        data["current_dbh_cm"] = -30

        with self.assertRaises(ValueError):
            calculate_annual_stock_change(
                **data
            )

    def test_net_removal_not_claimed(self):

        result = calculate_annual_stock_change(
            **BASE
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
