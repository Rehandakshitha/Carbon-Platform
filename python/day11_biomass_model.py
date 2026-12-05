
"""
Carbon Platform - Day 11

Preliminary aboveground biomass model.

Equation:
Chave et al. (2014)

AGB = 0.0673 * (rho * D**2 * H)**0.976

rho = wood density in g/cm3
D = diameter at breast height in cm
H = total tree height in metres

Output:
Aboveground dry biomass in kilograms.

IMPORTANT:
- Candidate equation for suitable woody trees.
- Not automatically valid for palms.
- Scientific approval is pending.
- Does not calculate annual CO2 removal.
"""

import math


# ==========================================
# 1. VALIDATE NUMERIC INPUTS
# ==========================================

def validate_positive(value, name):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be a number"
        )

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if value <= 0:
        raise ValueError(
            f"{name} must be greater than zero"
        )

    return float(value)


# ==========================================
# 2. ABOVEGROUND BIOMASS
# ==========================================

def calculate_agb_chave2014(
    *,
    wood_density_g_cm3,
    dbh_cm,
    height_m
):
    """
    Calculate aboveground dry biomass (kg).

    Inputs must use the stated units.

    This function performs mathematical
    validation only. Equation suitability
    and parameter provenance must be
    verified separately.
    """

    rho = validate_positive(
        wood_density_g_cm3,
        "Wood density"
    )

    dbh = validate_positive(
        dbh_cm,
        "DBH"
    )

    height = validate_positive(
        height_m,
        "Tree height"
    )

    biomass_kg = (
        0.0673
        * (rho * dbh**2 * height)**0.976
    )

    if not math.isfinite(biomass_kg):
        raise ValueError(
            "Calculated biomass is not finite"
        )

    return biomass_kg


# ==========================================
# 3. DEMONSTRATION
# ==========================================

def main():

    print("=== DAY 11: BIOMASS MODEL ===")

    print("\nEquation: Chave et al. (2014)")
    print("Status: CANDIDATE - NOT APPROVED")

    # Hypothetical input values.
    # These are NOT measurements of
    # a real tree.

    rho = 0.60
    dbh = 30.0
    height = 12.0

    result = calculate_agb_chave2014(
        wood_density_g_cm3=rho,
        dbh_cm=dbh,
        height_m=height
    )

    print("\n=== HYPOTHETICAL INPUTS ===")
    print("Wood density:", rho, "g/cm3")
    print("DBH:", dbh, "cm")
    print("Height:", height, "m")

    print("\n=== CALCULATION RESULT ===")

    print(
        "Aboveground biomass:",
        round(result, 2),
        "kg dry mass"
    )

    print("\nAnnual CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Candidate biomass "
        "calculation completed"
    )


if __name__ == "__main__":
    main()
