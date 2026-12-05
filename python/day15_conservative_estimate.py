
"""
CARBON PLATFORM - DAY 15
STEP 4: CONSERVATIVE STOCK-CHANGE SCENARIO

Uses the P5 from Step 3 as an
illustrative lower-percentile estimate.

Also demonstrates subtracting fixed,
synthetic losses from living biomass.

IMPORTANT:
- All model uncertainty is synthetic
- Loss values are synthetic
- Loss uncertainty is not modelled
- P5 is not a validated lower bound
- Living-stock loss is not necessarily
  an atmospheric CO2 emission
- No net atmospheric removal is calculated
"""

import json
import math
from pathlib import Path

from day15_monte_carlo import (
    OUTPUT_DIRECTORY,
    RESULT_COLUMN,
    SYNTHETIC
)

from day15_uncertainty_intervals import (
    CSV_PATH,
    SUMMARY_PATH,
    load_simulation_records,
    calculate_uncertainty_summary
)


OUTPUT_PATH = (
    OUTPUT_DIRECTORY
    / "day15_conservative_scenario.json"
)

LOSS_CATEGORIES = (
    "mortality",
    "pruning",
    "harvest",
    "fire"
)

SYNTHETIC_LOSSES = {
    "mortality": 5.0,
    "pruning": 4.0,
    "harvest": 8.0,
    "fire": 2.0
}


# ==========================================
# 1. VALIDATE NUMBERS
# ==========================================

def validate_number(value, name):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be numeric"
        )

    result = float(value)

    if not math.isfinite(result):
        raise ValueError(
            f"{name} must be finite"
        )

    return result


# ==========================================
# 2. CONSERVATIVE SCENARIO
# ==========================================

def calculate_conservative_scenario(
    *,
    uncertainty_summary,
    losses_kg_co2e,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstrations "
            "are permitted"
        )

    if not isinstance(
        uncertainty_summary, dict
    ):
        raise ValueError(
            "Uncertainty summary must "
            "be a dictionary"
        )

    summary = uncertainty_summary

    if summary.get("status") != (
        "SYNTHETIC_UNCERTAINTY_DEMONSTRATION"
    ):
        raise ValueError(
            "Invalid uncertainty summary status"
        )

    if summary.get("metric") != RESULT_COLUMN:
        raise ValueError(
            "Unexpected output metric"
        )

    if (
        summary.get("scientifically_approved")
        is not False
        or summary.get("empirically_calibrated")
        is not False
        or summary.get("net_co2_removal_calculated")
        is not False
        or summary.get("biomass_losses_included")
        is not False
        or summary.get(
            "validated_confidence_interval"
        ) is not False
    ):
        raise ValueError(
            "Unexpected scientific status flags"
        )

    run_count = summary.get(
        "simulation_count"
    )

    if (
        isinstance(run_count, bool)
        or not isinstance(run_count, int)
        or run_count <= 0
    ):
        raise ValueError(
            "Invalid simulation count"
        )

    keys = (
        "minimum",
        "mean",
        "p5",
        "median",
        "p95",
        "maximum"
    )

    values = {
        key: validate_number(
            summary.get(key),
            key
        )
        for key in keys
    }

    minimum = values["minimum"]
    mean_value = values["mean"]
    p5 = values["p5"]
    median = values["median"]
    p95 = values["p95"]
    maximum = values["maximum"]

    if not (
        0 <= minimum
        <= p5
        <= median
        <= p95
        <= maximum
    ):
        raise ValueError(
            "Simulation percentiles are "
            "not correctly ordered"
        )

    if not minimum <= mean_value <= maximum:
        raise ValueError(
            "Simulation mean is out of range"
        )

    # ======================================
    # 3. VALIDATE LOSS CATEGORIES
    # ======================================

    if not isinstance(
        losses_kg_co2e, dict
    ):
        raise ValueError(
            "Losses must be a dictionary"
        )

    if set(losses_kg_co2e) != set(
        LOSS_CATEGORIES
    ):
        raise ValueError(
            "Losses must contain exactly "
            "mortality, pruning, harvest, fire"
        )

    validated_losses = {}

    for category in LOSS_CATEGORIES:

        loss = validate_number(
            losses_kg_co2e[category],
            category
        )

        if loss < 0:
            raise ValueError(
                f"{category} loss cannot be negative"
            )

        validated_losses[category] = loss

    total_losses = math.fsum(
        validated_losses.values()
    )

    # ======================================
    # 4. ILLUSTRATIVE LOWER PERCENTILE
    # ======================================

    lower_percentile_before_losses = p5

    # Deduct hypothetical losses from
    # living-biomass stock change.
    #
    # A negative result is allowed:
    # it would mean a reduction in
    # living carbon stock in this scenario.
    #
    # This is NOT net atmospheric CO2 removal.

    adjusted_change = (
        lower_percentile_before_losses
        - total_losses
    )

    if not all(
        math.isfinite(x)
        for x in (
            total_losses,
            adjusted_change
        )
    ):
        raise ValueError(
            "Scenario calculation is not finite"
        )

    return {
        "status": "SYNTHETIC_SCENARIO_ONLY",
        "simulation_count": run_count,
        "source_metric": RESULT_COLUMN,
        "unit": "kg CO2-equivalent",
        "period": "synthetic_age_5_to_6",
        "p5_before_losses_kg_co2eq": p5,
        "median_before_losses_kg_co2eq": median,
        "p95_before_losses_kg_co2eq": p95,
        "losses_kg_co2eq": validated_losses,
        "total_losses_kg_co2eq": total_losses,
        "p5_minus_fixed_losses_kg_co2eq": (
            adjusted_change
        ),
        "is_living_biomass_stock_change": True,
        "loss_uncertainty_modelled": False,
        "retained_carbon_pools_fully_modelled": False,
        "is_verified_conservative_bound": False,
        "scientifically_approved": False,
        "net_atmospheric_co2_removal_calculated": False,
        "provenance": SYNTHETIC
    }


# ==========================================
# 5. SAVE SCENARIO
# ==========================================

def save_conservative_scenario(
    result,
    destination
):

    path = Path(destination)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=2
        )

    return path


# ==========================================
# 6. MAIN
# ==========================================

def main():

    print(
        "=== DAY 15: CONSERVATIVE SCENARIO ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Data: SYNTHETIC")

    # Load our actual saved Step 3 summary.
    with SUMMARY_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        summary = json.load(file)

    # Confirm the saved summary still
    # agrees with the simulation CSV.
    records = load_simulation_records(
        CSV_PATH
    )

    recomputed = calculate_uncertainty_summary(
        records
    )

    if (
        summary.get("simulation_count")
        != recomputed["simulation_count"]
    ):
        raise ValueError(
            "Summary and simulation count "
            "do not match"
        )

    for key in (
        "minimum",
        "mean",
        "p5",
        "median",
        "p95",
        "maximum"
    ):
        if not math.isclose(
            summary[key],
            recomputed[key],
            rel_tol=1e-10,
            abs_tol=1e-10
        ):
            raise ValueError(
                f"Saved summary is inconsistent: {key}"
            )

    result = calculate_conservative_scenario(
        uncertainty_summary=summary,
        losses_kg_co2e=SYNTHETIC_LOSSES,
        provenance=SYNTHETIC
    )

    print("\n=== SIMULATION PERCENTILES ===")

    print(
        "P5:",
        f"{result['p5_before_losses_kg_co2eq']:.4f}",
        "kg CO2e"
    )

    print(
        "Median:",
        f"{result['median_before_losses_kg_co2eq']:.4f}",
        "kg CO2e"
    )

    print(
        "P95:",
        f"{result['p95_before_losses_kg_co2eq']:.4f}",
        "kg CO2e"
    )

    print("\n=== SYNTHETIC BIOMASS LOSSES ===")

    for name, value in result[
        "losses_kg_co2eq"
    ].items():

        print(
            f"{name}: {value:.4f} kg CO2e"
        )

    print(
        "Total losses:",
        f"{result['total_losses_kg_co2eq']:.4f}",
        "kg CO2e"
    )

    print("\n=== ILLUSTRATIVE LOWER SCENARIO ===")

    print(
        "P5 before losses:",
        f"{result['p5_before_losses_kg_co2eq']:.4f}"
    )

    print(
        "P5 minus fixed losses:",
        f"{result['p5_minus_fixed_losses_kg_co2eq']:.4f}",
        "kg CO2e"
    )

    print("\nVerified conservative bound: NO")
    print("Loss uncertainty modelled: NO")
    print("Net atmospheric CO2 removal: NOT CALCULATED")

    saved_path = save_conservative_scenario(
        result,
        OUTPUT_PATH
    )

    print("\nResult saved:", saved_path)

    print(
        "\nSUCCESS: Conservative scenario "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
