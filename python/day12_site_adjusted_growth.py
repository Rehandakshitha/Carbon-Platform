
"""
CARBON PLATFORM - DAY 12
STEP 3: SITE-ADJUSTED TREE GROWTH

Combines:
1. Day 11 Chapman-Richards growth model
2. Day 12 environmental modifier model
3. Day 11 carbon stock conversion

The modifier is applied ONLY to the
potential aboveground biomass increment,
not to the tree's existing biomass stock.

SCIENTIFIC STATUS:
SYNTHETIC DEMONSTRATION ONLY.

No species-specific calibration.
No mortality or harvest accounting.
No annual net CO2 removal calculated.
"""

from day11_growth_curve import (
    calculate_growth_interval
)

from day11_carbon_stock import (
    calculate_carbon_stock
)

from day12_environmental_modifiers import (
    calculate_environmental_modifier
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"


def calculate_site_adjusted_growth(
    *,
    start_age_years,
    end_age_years,
    max_agb_kg,
    growth_rate_per_year,
    shape_parameter,
    root_to_shoot_ratio,
    carbon_fraction,
    factors,
    growth_parameters_provenance,
    factor_provenance
):

    # ======================================
    # 1. CHECK SCIENTIFIC PROVENANCE
    # ======================================

    if growth_parameters_provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic growth parameters "
            "are supported in this prototype"
        )

    # ======================================
    # 2. CALCULATE POTENTIAL GROWTH
    # ======================================

    baseline = calculate_growth_interval(
        start_age_years=start_age_years,
        end_age_years=end_age_years,
        max_agb_kg=max_agb_kg,
        growth_rate_per_year=growth_rate_per_year,
        shape_parameter=shape_parameter,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    # ======================================
    # 3. ENVIRONMENTAL MODIFIER
    # ======================================

    environment = calculate_environmental_modifier(
        factors=factors,
        provenance=factor_provenance
    )

    combined = environment["combined_modifier"]

    # ======================================
    # 4. APPLY MODIFIER TO GROWTH ONLY
    # ======================================

    start_agb = baseline["start_agb_kg"]

    potential_agb_change = baseline[
        "agb_change_kg"
    ]

    if potential_agb_change < 0:
        raise ValueError(
            "Expected nonnegative potential "
            "growth from the supplied curve"
        )

    adjusted_agb_change = (
        potential_agb_change * combined
    )

    # Do not multiply existing biomass
    # by the environmental modifier.
    adjusted_end_agb = (
        start_agb + adjusted_agb_change
    )

    # ======================================
    # 5. CONVERT ADJUSTED BIOMASS TO CO2
    # ======================================

    adjusted_end_stock = calculate_carbon_stock(
        agb_kg=adjusted_end_agb,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    start_co2 = baseline[
        "start_co2_stock_kg"
    ]

    adjusted_end_co2 = adjusted_end_stock[
        "co2_stock_equivalent_kg_co2"
    ]

    adjusted_co2_change = (
        adjusted_end_co2 - start_co2
    )

    elapsed_years = (
        end_age_years - start_age_years
    )

    annualized_change = (
        adjusted_co2_change / elapsed_years
    )

    # ======================================
    # 6. RETURN RESULTS
    # ======================================

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "scientifically_approved": False,
        "calibrated": False,
        "baseline_treated_as_potential_growth": True,
        "modifier_applied_to_increment_only": True,
        "environmental_modifier": combined,
        "start_agb_kg": start_agb,
        "baseline_end_agb_kg": baseline[
            "end_agb_kg"
        ],
        "adjusted_end_agb_kg": adjusted_end_agb,
        "potential_agb_change_kg": (
            potential_agb_change
        ),
        "adjusted_agb_change_kg": (
            adjusted_agb_change
        ),
        "start_co2_stock_kg": start_co2,
        "adjusted_end_co2_stock_kg": (
            adjusted_end_co2
        ),
        "baseline_co2_change_kg": baseline[
            "co2_stock_change_kg"
        ],
        "adjusted_co2_change_kg": (
            adjusted_co2_change
        ),
        "annualized_stock_change_kg_co2_per_year": (
            annualized_change
        ),
        "net_removal_calculated": False
    }


# ==========================================
# 7. DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 12: SITE-ADJUSTED GROWTH ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Input data: SYNTHETIC")

    factors = {
        "light": 0.95,
        "temperature": 1.00,
        "water": 0.85,
        "soil": 0.90,
        "stress": 0.90
    }

    result = calculate_site_adjusted_growth(
        start_age_years=5,
        end_age_years=6,

        max_agb_kg=1000.0,
        growth_rate_per_year=0.10,
        shape_parameter=2.0,

        root_to_shoot_ratio=0.20,
        carbon_fraction=0.47,

        factors=factors,

        growth_parameters_provenance=SYNTHETIC,
        factor_provenance=SYNTHETIC
    )

    print("\n=== ENVIRONMENTAL FACTOR ===")

    print(
        "Combined modifier:",
        round(result["environmental_modifier"], 6)
    )

    print("\n=== ABOVEGROUND BIOMASS ===")

    print(
        "Starting AGB:",
        round(result["start_agb_kg"], 2),
        "kg"
    )

    print(
        "Potential ending AGB:",
        round(result["baseline_end_agb_kg"], 2),
        "kg"
    )

    print(
        "Adjusted ending AGB:",
        round(result["adjusted_end_agb_kg"], 2),
        "kg"
    )

    print(
        "Potential AGB increase:",
        round(result["potential_agb_change_kg"], 2),
        "kg"
    )

    print(
        "Adjusted AGB increase:",
        round(result["adjusted_agb_change_kg"], 2),
        "kg"
    )

    print("\n=== CO2 STOCK CHANGE ===")

    print(
        "Baseline stock increase:",
        round(result["baseline_co2_change_kg"], 2),
        "kg CO2"
    )

    print(
        "Adjusted stock increase:",
        round(result["adjusted_co2_change_kg"], 2),
        "kg CO2"
    )

    print(
        "Annualized adjusted stock change:",
        round(
            result[
                "annualized_stock_change_kg_co2_per_year"
            ],
            2
        ),
        "kg CO2/year"
    )

    print("\nCarbon losses: NOT INCLUDED")
    print("Net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Site-adjusted growth "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
