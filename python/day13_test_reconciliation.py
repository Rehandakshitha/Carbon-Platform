
import math
import unittest

from day13_reconciliation import (
    reconcile_tiers,
    make_matching_demo,
    build_existing_model_records
)


class TestReconciliation(unittest.TestCase):

    def test_existing_models_blocked(self):
        tier2, tier3 = build_existing_model_records()
        result = reconcile_tiers(tier2, tier3)

        self.assertEqual(
            result["status"], "BLOCKED"
        )

        self.assertIsNone(
            result["percent_difference"]
        )

    def test_compatible_20_percent(self):
        result = reconcile_tiers(
            make_matching_demo(100),
            make_matching_demo(120)
        )

        self.assertAlmostEqual(
            result["percent_difference"], 20
        )

        self.assertEqual(
            result["review_flag"], "NO_FLAG"
        )

    def test_large_difference_flagged(self):
        result = reconcile_tiers(
            make_matching_demo(100),
            make_matching_demo(145)
        )

        self.assertAlmostEqual(
            result["percent_difference"], 45
        )

        self.assertEqual(
            result["review_flag"], "REVIEW"
        )

    def test_exact_threshold(self):
        result = reconcile_tiers(
            make_matching_demo(100),
            make_matching_demo(130)
        )

        self.assertEqual(
            result["review_flag"], "NO_FLAG"
        )

    def test_equal_values(self):
        result = reconcile_tiers(
            make_matching_demo(100),
            make_matching_demo(100)
        )

        self.assertEqual(
            result["percent_difference"], 0
        )

    def test_both_zero(self):
        result = reconcile_tiers(
            make_matching_demo(0),
            make_matching_demo(0)
        )

        self.assertEqual(
            result["percent_difference"], 0
        )

    def test_zero_reference_blocked(self):
        result = reconcile_tiers(
            make_matching_demo(0),
            make_matching_demo(20)
        )

        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_different_entity_blocked(self):
        a = make_matching_demo(100)
        b = make_matching_demo(120)

        b["entity_id"] = "OTHER_TREE"

        result = reconcile_tiers(a, b)

        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_different_period_blocked(self):
        a = make_matching_demo(100)
        b = make_matching_demo(120)

        b["period_id"] = "OTHER_YEAR"

        result = reconcile_tiers(a, b)

        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_wrong_unit_blocked(self):
        a = make_matching_demo(100)
        b = make_matching_demo(120)

        b["unit"] = "g C/m2/day"

        result = reconcile_tiers(a, b)

        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_allocation_not_stock_change(self):
        a = make_matching_demo(100)
        b = make_matching_demo(120)

        b["quantity"] = "wood_npp_allocation"

        result = reconcile_tiers(a, b)

        self.assertEqual(
            result["status"], "BLOCKED"
        )

    def test_missing_metadata_rejected(self):
        a = make_matching_demo(100)

        del a["pool"]

        with self.assertRaises(ValueError):
            reconcile_tiers(
                a, make_matching_demo(120)
            )

    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            reconcile_tiers(
                make_matching_demo(math.nan),
                make_matching_demo(120)
            )

    def test_invalid_threshold_rejected(self):
        with self.assertRaises(ValueError):
            reconcile_tiers(
                make_matching_demo(100),
                make_matching_demo(120),
                review_threshold_percent=-5
            )

    def test_scientific_approval_not_claimed(self):
        result = reconcile_tiers(
            make_matching_demo(100),
            make_matching_demo(120)
        )

        self.assertFalse(
            result[
                "scientific_reconciliation_completed"
            ]
        )

        self.assertFalse(
            result["net_removal_calculated"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
