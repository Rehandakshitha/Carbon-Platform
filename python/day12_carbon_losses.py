
"""
CARBON PLATFORM - DAY 12
STEP 4: CARBON LOSS ACCOUNTING

Purpose:
Calculate living-biomass carbon stock
remaining after specified loss events.

Loss categories:
- Mortality
- Pruning
- Harvest
- Fire

All inputs are kg CO2 equivalent.

IMPORTANT:
These losses represent transfers/removals
from the living-tree biomass pool.

They are NOT automatically atmospheric
CO2 emissions.

Deadwood, harvested wood products,
soil carbon and atmospheric transfers
are NOT tracked in this prototype.

Scientific status: SYNTHETIC ONLY
"""

import math

from day12_site_adjusted_growth import (
    calculate_site_adjusted_growth
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

LOSS_TYPES = (
    "mortality",
    "pruning",
    "harvest",
    "fire"
)


# ==========================================
# 1. NUMERIC VALIDATION
# ==========================================

def validate_number(
    value,
    name,
    allow_negative=False
):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be numeric"
        )

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if not allow_negative and value < 0:
        raise ValueError(
            f"{name} cannot be negative"
        )

    return value


# ==========================================
# 2. CARBON LOSS ACCOUNTING
# ==========================================

def calculate_living_biomass_accounting(
    *,
    start_co2_stock_kg,
    gross_co2_stock_change_kg,
    elapsed_years,
    losses_kg_co2,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are currently supported"
        )

    start_stock = validate_number(
        start_co2_stock_kg,
        "Starting stock"
    )

    gross_change = validate_number(
        gross_co2_stock_change_kg,
        "Gross stock change",
        allow_negative=True
    )

    years = validate_number(
        elapsed_years,
        "Elapsed years"
    )

    if years <= 0:
        raise ValueError(
            "Elapsed years must be positive"
        )

    if not isinstance(losses_kg_co2, dict):
        raise ValueError(
            "Losses must be a dictionary"
        )

    missing = [
        name for name in LOSS_TYPES
        if name not in losses_kg_co2
    ]

    extra = [
        name for name in losses_kg_co2
        if name not in LOSS_TYPES
    ]

    if missing or extra:
        raise ValueError(
            f"Invalid loss categories. "
            f"Missing: {missing}, Extra: {extra}"
        )

    validated_losses = {}

    for name in LOSS_TYPES:
        validated_losses[name] = (
            validate_number(
                losses_kg_co2[name],
                name
            )
        )

    total_losses = math.fsum(
        validated_losses.values()
    )

    # Stock that would exist at the
    # end of the interval before
    # accounting for loss events.
    end_stock_before_losses = (
        start_stock + gross_change
    )

    if (
        not math.isfinite(end_stock_before_losses)
        or end_stock_before_losses < 0
    ):
        raise ValueError(
            "Available ending biomass stock "
            "must be finite and nonnegative"
        )

    # Cannot remove more living biomass
    # than is available in this pool.
    if total_losses > end_stock_before_losses:
        raise ValueError(
            "Losses exceed available "
            "living biomass stock"
        )

    end_stock_after_losses = (
        end_stock_before_losses - total_losses
    )

    stock_change_after_losses = (
        end_stock_after_losses - start_stock
    )

    annualized_stock_change = (
        stock_change_after_losses / years
    )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "accounting_boundary": (
            "LIVING_TREE_BIOMASS_POOL_ONLY"
        ),
        "start_stock_kg_co2": start_stock,
        "gross_stock_change_kg_co2": gross_change,
        "stock_before_losses_kg_co2": (
            end_stock_before_losses
        ),
        "losses_kg_co2": validated_losses,
        "total_losses_kg_co2": total_losses,
        "end_stock_after_losses_kg_co2": (
            end_stock_after_losses
        ),
        "stock_change_after_losses_kg_co2": (
            stock_change_after_losses
        ),
        "annualized_stock_change_kg_co2_per_year": (
            annualized_stock_change
        ),
        "atmospheric_emissions_calculated": False,
        "harvested_wood_products_tracked": False,
        "net_removal_calculated": False,
        "scientifically_approved": False
    }


# ==========================================
# 3. INTEGRATED DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 12: CARBON LOSS ACCOUNTING ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    # First calculate site-adjusted
    # growth using our Step 3 model.
    growth = calculate_site_adjusted_growth(
        start_age_years=5,
        end_age_years=6,
        max_agb_kg=1000.0,
        growth_rate_per_year=0.10,
        shape_parameter=2.0,
        root_to_shoot_ratio=0.20,
        carbon_fraction=0.47,
        factors={
            "light": 0.95,
            "temperature": 1.00,
            "water": 0.85,
            "soil": 0.90,
            "stress": 0.90
        },
        growth_parameters_provenance=SYNTHETIC,
        factor_provenance=SYNTHETIC
    )

    # Hypothetical biomass-pool losses.
    losses = {
        "mortality": 5.0,
        "pruning": 4.0,
        "harvest": 8.0,
        "fire": 2.0
    }

    result = calculate_living_biomass_accounting(
        start_co2_stock_kg=(
            growth["start_co2_stock_kg"]
        ),
        gross_co2_stock_change_kg=(
            growth["adjusted_co2_change_kg"]
        ),
        elapsed_years=1.0,
        losses_kg_co2=losses,
        provenance=SYNTHETIC
    )

    print("\n=== GROWTH ===")

    print(
        "Starting stock:",
        round(result["start_stock_kg_co2"], 2),
        "kg CO2"
    )

    print(
        "Stock increase before losses:",
        round(
            result["gross_stock_change_kg_co2"],
            2
        ),
        "kg CO2"
    )

    print("\n=== LOSS CATEGORIES ===")

    for name, value in result[
        "losses_kg_co2"
    ].items():

        print(
            f"{name}: {value:.2f} kg CO2"
        )

    print(
        "\nTotal biomass-pool losses:",
        round(result["total_losses_kg_co2"], 2),
        "kg CO2"
    )

    print("\n=== FINAL LIVING BIOMASS STOCK ===")

    print(
        "Ending stock after losses:",
        round(
            result[
                "end_stock_after_losses_kg_co2"
            ],
            2
        ),
        "kg CO2"
    )

    print(
        "Stock change after losses:",
        round(
            result[
                "stock_change_after_losses_kg_co2"
            ],
            2
        ),
        "kg CO2"
    )

    print(
        "Annualized stock change:",
        round(
            result[
                "annualized_stock_change_kg_co2_per_year"
            ],
            2
        ),
        "kg CO2/year"
    )

    print("\nAtmospheric emissions: NOT CALCULATED")
    print("Net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Carbon loss accounting "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
