
import json
import math
import tempfile
import unittest
from pathlib import Path

from day15_conservative_estimate import (
    calculate_conservative_scenario,
    save_conservative_scenario,
    SYNTHETIC_LOSSES
)

from day15_monte_carlo import (
    RESULT_COLUMN,
    SYNTHETIC
)


def make_summary():
    return {
        "status": (
            "SYNTHETIC_UNCERTAINTY_DEMONSTRATION"
        ),
        "simulation_count": 1000,
        "metric": RESULT_COLUMN,
        "minimum": 30.6401,
        "mean": 64.2186,
        "p5": 41.1330,
        "median": 62.6383,
        "p95": 91.6274,
        "maximum": 124.0264,
        "empirically_calibrated": False,
        "scientifically_approved": False,
        "validated_confidence_interval": False,
        "biomass_losses_included": False,
        "net_co2_removal_calculated": False
    }


def calculate(
    summary=None,
    losses=None,
    provenance=SYNTHETIC
):
    return calculate_conservative_scenario(
        uncertainty_summary=(
            make_summary()
            if summary is None
            else summary
        ),
        losses_kg_co2e=(
            dict(SYNTHETIC_LOSSES)
            if losses is None
            else losses
        ),
        provenance=provenance
    )


class TestConservativeScenario(unittest.TestCase):

    def test_known_result(self):
        result = calculate()

        self.assertAlmostEqual(
            result["p5_minus_fixed_losses_kg_co2eq"],
            22.1330,
            places=4
        )

    def test_total_losses(self):
        result = calculate()

        self.assertAlmostEqual(
            result["total_losses_kg_co2eq"],
            19.0
        )

    def test_p5_unchanged(self):
        result = calculate()

        self.assertAlmostEqual(
            result["p5_before_losses_kg_co2eq"],
            41.1330
        )

    def test_zero_losses(self):
        losses = {
            name: 0.0
            for name in SYNTHETIC_LOSSES
        }

        result = calculate(losses=losses)

        self.assertAlmostEqual(
            result["p5_minus_fixed_losses_kg_co2eq"],
            41.1330
        )

    def test_negative_stock_change_allowed(self):
        losses = dict(SYNTHETIC_LOSSES)
        losses["harvest"] = 100.0

        result = calculate(losses=losses)

        self.assertLess(
            result["p5_minus_fixed_losses_kg_co2eq"],
            0
        )

    def test_negative_loss_rejected(self):
        losses = dict(SYNTHETIC_LOSSES)
        losses["fire"] = -1.0

        with self.assertRaises(ValueError):
            calculate(losses=losses)

    def test_nonfinite_loss_rejected(self):
        losses = dict(SYNTHETIC_LOSSES)
        losses["mortality"] = math.nan

        with self.assertRaises(ValueError):
            calculate(losses=losses)

    def test_boolean_loss_rejected(self):
        losses = dict(SYNTHETIC_LOSSES)
        losses["fire"] = True

        with self.assertRaises(ValueError):
            calculate(losses=losses)

    def test_missing_loss_rejected(self):
        losses = dict(SYNTHETIC_LOSSES)
        del losses["pruning"]

        with self.assertRaises(ValueError):
            calculate(losses=losses)

    def test_extra_loss_rejected(self):
        losses = dict(SYNTHETIC_LOSSES)
        losses["unknown"] = 1.0

        with self.assertRaises(ValueError):
            calculate(losses=losses)

    def test_invalid_percentile_order(self):
        summary = make_summary()
        summary["p5"] = 100.0

        with self.assertRaises(ValueError):
            calculate(summary=summary)

    def test_invalid_scientific_status(self):
        summary = make_summary()
        summary["scientifically_approved"] = True

        with self.assertRaises(ValueError):
            calculate(summary=summary)

    def test_invalid_provenance(self):
        with self.assertRaises(ValueError):
            calculate(
                provenance="UNVERIFIED_REAL_DATA"
            )

    def test_no_verified_removal_claim(self):
        result = calculate()

        self.assertFalse(
            result["is_verified_conservative_bound"]
        )

        self.assertFalse(
            result["loss_uncertainty_modelled"]
        )

        self.assertFalse(
            result[
                "net_atmospheric_co2_removal_calculated"
            ]
        )

    def test_json_saved(self):
        result = calculate()

        with tempfile.TemporaryDirectory() as temp:
            destination = (
                Path(temp) / "result.json"
            )

            saved = save_conservative_scenario(
                result,
                destination
            )

            self.assertTrue(saved.exists())

            with saved.open(
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            self.assertEqual(
                data["status"],
                "SYNTHETIC_SCENARIO_ONLY"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
