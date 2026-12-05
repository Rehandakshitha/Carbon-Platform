
"""
Carbon Platform - Day 11

Step 3: Biomass and Carbon Stock Conversion

Calculates:
1. Aboveground biomass
2. Belowground biomass
3. Total biomass
4. Stored carbon
5. CO2 mass equivalent of stored carbon

IMPORTANT:
These are STOCK calculations, not
annual CO2 removal calculations.

Scientific parameter approval is pending.
"""

import math

from day11_biomass_model import (
    calculate_agb_chave2014
)


# ==========================================
# 1. VALIDATE NUMERIC VALUES
# ==========================================

def validate_nonnegative(value, name):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be numeric"
        )

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if value < 0:
        raise ValueError(
            f"{name} cannot be negative"
        )

    return float(value)


# ==========================================
# 2. CALCULATE CARBON STOCK
# ==========================================

def calculate_carbon_stock(
    *,
    agb_kg,
    root_to_shoot_ratio,
    carbon_fraction
):

    agb = validate_nonnegative(
        agb_kg,
        "Aboveground biomass"
    )

    root_ratio = validate_nonnegative(
        root_to_shoot_ratio,
        "Root-to-shoot ratio"
    )

    cf = validate_nonnegative(
        carbon_fraction,
        "Carbon fraction"
    )

    if not (0 < cf <= 1):
        raise ValueError(
            "Carbon fraction must be "
            "greater than 0 and at most 1"
        )

    # Belowground dry biomass
    bgb_kg = agb * root_ratio

    # Total dry biomass
    total_biomass_kg = agb + bgb_kg

    # Carbon stored in biomass
    carbon_stock_kg_c = (
        total_biomass_kg * cf
    )

    # Mass of CO2 corresponding to
    # the carbon atoms stored in biomass.
    co2_stock_equivalent_kg_co2 = (
        carbon_stock_kg_c * 44 / 12
    )

    results = {
        "agb_kg": agb,
        "bgb_kg": bgb_kg,
        "total_biomass_kg": total_biomass_kg,
        "carbon_stock_kg_c": carbon_stock_kg_c,
        "co2_stock_equivalent_kg_co2": (
            co2_stock_equivalent_kg_co2
        )
    }

    if not all(
        math.isfinite(value)
        for value in results.values()
    ):
        raise ValueError(
            "Calculation produced a "
            "non-finite result"
        )

    return results


# ==========================================
# 3. RUN HYPOTHETICAL EXAMPLE
# ==========================================

def main():

    print("=== DAY 11: CARBON STOCK MODEL ===")

    print("\nStatus: DEMONSTRATION ONLY")
    print("Scientific approval: PENDING")

    # Hypothetical woody tree measurements.
    wood_density = 0.60
    dbh = 30.0
    height = 12.0

    # Illustrative parameters.
    root_ratio = 0.20
    carbon_fraction = 0.47

    # Step A: Aboveground biomass
    agb = calculate_agb_chave2014(
        wood_density_g_cm3=wood_density,
        dbh_cm=dbh,
        height_m=height
    )

    # Step B: Carbon stock conversion
    result = calculate_carbon_stock(
        agb_kg=agb,
        root_to_shoot_ratio=root_ratio,
        carbon_fraction=carbon_fraction
    )

    print("\n=== INPUTS ===")
    print("Wood density:", wood_density, "g/cm3")
    print("DBH:", dbh, "cm")
    print("Height:", height, "m")
    print("Root-to-shoot ratio:", root_ratio)
    print("Carbon fraction:", carbon_fraction)

    print("\n=== BIOMASS RESULTS ===")

    print(
        "Aboveground biomass:",
        round(result["agb_kg"], 2),
        "kg dry mass"
    )

    print(
        "Belowground biomass:",
        round(result["bgb_kg"], 2),
        "kg dry mass"
    )

    print(
        "Total biomass:",
        round(result["total_biomass_kg"], 2),
        "kg dry mass"
    )

    print("\n=== CARBON RESULTS ===")

    print(
        "Stored carbon:",
        round(result["carbon_stock_kg_c"], 2),
        "kg C"
    )

    print(
        "CO2 mass equivalent of stored carbon:",
        round(
            result[
                "co2_stock_equivalent_kg_co2"
            ],
            2
        ),
        "kg CO2"
    )

    print("\nAnnual CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Carbon stock "
        "calculation completed"
    )


if __name__ == "__main__":
    main()
