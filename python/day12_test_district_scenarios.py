
import unittest

from day12_district_scenarios import (
    run_scenarios,
    SPECIES_DEMOS,
    DISTRICT_DEMOS
)


class TestDistrictScenarios(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = run_scenarios()

    def test_nine_scenarios(self):
        self.assertEqual(
            len(self.rows), 9
        )

    def test_unique_species_district_pairs(self):
        pairs = {
            (r["species"], r["district"])
            for r in self.rows
        }

        self.assertEqual(len(pairs), 9)

    def test_all_expected_species(self):
        actual = {
            r["species"] for r in self.rows
        }

        self.assertEqual(
            actual, set(SPECIES_DEMOS)
        )

    def test_all_expected_districts(self):
        actual = {
            r["district"] for r in self.rows
        }

        self.assertEqual(
            actual, set(DISTRICT_DEMOS)
        )

    def test_stock_balance(self):
        for row in self.rows:
            with self.subTest(
                species=row["species"],
                district=row["district"]
            ):
                expected = (
                    row["starting_stock"]
                    + row["gross_change"]
                    - row["total_losses"]
                )

                self.assertAlmostEqual(
                    row["ending_stock"],
                    expected,
                    places=6
                )

    def test_losses_deducted(self):
        for row in self.rows:
            self.assertAlmostEqual(
                row["change_after_losses"],
                row["gross_change"]
                - row["total_losses"],
                places=6
            )

    def test_all_results_provisional(self):
        for row in self.rows:
            self.assertEqual(
                row["status"],
                "SYNTHETIC_ONLY"
            )
            self.assertFalse(
                row["calibrated"]
            )
            self.assertFalse(
                row["net_removal_calculated"]
            )

    def test_profiles_change_demo_results(self):
        mango = {
            row["district"]: row
            for row in self.rows
            if row["species"] == "Mango"
        }

        self.assertNotAlmostEqual(
            mango["Colombo"]["gross_change"],
            mango["Kandy"]["gross_change"],
            places=6
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
