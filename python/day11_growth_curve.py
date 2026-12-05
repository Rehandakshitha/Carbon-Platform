
"""
CARBON PLATFORM - DAY 11
STEP 5: CHAPMAN-RICHARDS GROWTH CURVE

DEMONSTRATION ONLY.

A, k and p must be provided explicitly.
No species-specific coefficients are assumed.

For this prototype, B(t) represents
ABOVEGROUND dry biomass in kilograms.

This is NOT an approved annual net
CO2-removal model.
"""

import math

from day11_carbon_stock import (
    calculate_carbon_stock
)


# ==========================================
# 1. INPUT VALIDATION
# ==========================================

def check_number(value, name, allow_zero=False):

    if isinstance(value, bool) or not isinstance(
        value, (int, float)
    ):
        raise ValueError(f"{name} must be numeric")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")

    if allow_zero:
        if value < 0:
            raise ValueError(
                f"{name} cannot be negative"
            )
    else:
        if value <= 0:
            raise ValueError(
                f"{name} must be positive"
            )

    return value


# ==========================================
# 2. CHAPMAN-RICHARDS EQUATION
# ==========================================

def calculate_growth_biomass(
    *,
    age_years,
    max_agb_kg,
    growth_rate_per_year,
    shape_parameter
):
    """
    Predicted ABOVEGROUND dry biomass, kg.

    B(t) = A * (1 - exp(-k*t)) ** p

    The coefficients are mathematical inputs,
    not automatically selected species traits.
    """

    t = check_number(
        age_years, "Age", allow_zero=True
    )

    A = check_number(
        max_agb_kg, "Maximum AGB"
    )

    k = check_number(
        growth_rate_per_year, "Growth rate"
    )

    p = check_number(
        shape_parameter, "Shape parameter"
    )

    # Numerically stable version of:
    # 1 - exp(-k*t)
    growth_fraction = -math.expm1(-k * t)

    biomass = A * growth_fraction**p

    if not math.isfinite(biomass):
        raise ValueError(
            "Predicted biomass is not finite"
        )

    return biomass


# ==========================================
# 3. GROWTH BETWEEN TWO AGES
# ==========================================

def calculate_growth_interval(
    *,
    start_age_years,
    end_age_years,
    max_agb_kg,
    growth_rate_per_year,
    shape_parameter,
    root_to_shoot_ratio,
    carbon_fraction
):

    start = check_number(
        start_age_years,
        "Starting age",
        allow_zero=True
    )

    end = check_number(
        end_age_years,
        "Ending age",
        allow_zero=True
    )

    if end <= start:
        raise ValueError(
            "Ending age must be greater "
            "than starting age"
        )

    parameters = {
        "max_agb_kg": max_agb_kg,
        "growth_rate_per_year": growth_rate_per_year,
        "shape_parameter": shape_parameter
    }

    start_agb = calculate_growth_biomass(
        age_years=start,
        **parameters
    )

    end_agb = calculate_growth_biomass(
        age_years=end,
        **parameters
    )

    start_stock = calculate_carbon_stock(
        agb_kg=start_agb,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    end_stock = calculate_carbon_stock(
        agb_kg=end_agb,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    start_co2 = start_stock[
        "co2_stock_equivalent_kg_co2"
    ]

    end_co2 = end_stock[
        "co2_stock_equivalent_kg_co2"
    ]

    interval_change = end_co2 - start_co2
    elapsed_years = end - start

    return {
        "start_agb_kg": start_agb,
        "end_agb_kg": end_agb,
        "agb_change_kg": end_agb - start_agb,
        "start_co2_stock_kg": start_co2,
        "end_co2_stock_kg": end_co2,
        "co2_stock_change_kg": interval_change,
        "annualized_change_kg_co2_per_year": (
            interval_change / elapsed_years
        ),
        "net_removal_calculated": False,
        "status": "SYNTHETIC_DEMONSTRATION"
    }


# ==========================================
# 4. DEMONSTRATION
# ==========================================

def main():

    print("=== DAY 11: GROWTH CURVE MODEL ===")

    print("\nScientific status: NOT APPROVED")
    print("Input data: SYNTHETIC")

    # Fictional mathematical example.
    # NOT fitted to any real tree species.
    A = 1000.0
    k = 0.10
    p = 2.0

    start_age = 5.0
    end_age = 6.0

    result = calculate_growth_interval(
        start_age_years=start_age,
        end_age_years=end_age,
        max_agb_kg=A,
        growth_rate_per_year=k,
        shape_parameter=p,
        root_to_shoot_ratio=0.20,
        carbon_fraction=0.47
    )

    print("\n=== SYNTHETIC PARAMETERS ===")
    print("Maximum AGB:", A, "kg")
    print("Growth rate:", k, "per year")
    print("Shape parameter:", p)

    print("\n=== PREDICTED BIOMASS ===")

    print(
        "Age 5:",
        round(result["start_agb_kg"], 2),
        "kg"
    )

    print(
        "Age 6:",
        round(result["end_agb_kg"], 2),
        "kg"
    )

    print(
        "AGB change:",
        round(result["agb_change_kg"], 2),
        "kg"
    )

    print("\n=== CO2 STOCK CHANGE ===")

    print(
        "Start CO2-equivalent stock:",
        round(result["start_co2_stock_kg"], 2),
        "kg"
    )

    print(
        "End CO2-equivalent stock:",
        round(result["end_co2_stock_kg"], 2),
        "kg"
    )

    print(
        "Stock increase:",
        round(result["co2_stock_change_kg"], 2),
        "kg CO2"
    )

    print(
        "Annualized stock change:",
        round(
            result[
                "annualized_change_kg_co2_per_year"
            ],
            2
        ),
        "kg CO2/year"
    )

    print("\nNet CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Growth curve "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
