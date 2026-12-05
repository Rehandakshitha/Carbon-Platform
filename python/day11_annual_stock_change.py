
"""
CARBON PLATFORM - DAY 11
STEP 4: ANNUAL CARBON STOCK CHANGE

Purpose:
Compare the estimated CO2-equivalent
biomass stock of the same tree at
two different dates.

This is NOT a verified net CO2
removal calculation.

All demonstration inputs and
parameters are hypothetical.
"""

from datetime import date
import re

from day11_biomass_model import (
    calculate_agb_chave2014
)

from day11_carbon_stock import (
    calculate_carbon_stock
)


# ==========================================
# 1. VALIDATE MEASUREMENT DATES
# ==========================================

def parse_date(value, name):

    if not isinstance(value, str):
        raise ValueError(
            f"{name} must be YYYY-MM-DD"
        )

    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}",
        value
    ):
        raise ValueError(
            f"{name} must be YYYY-MM-DD"
        )

    try:
        return date.fromisoformat(value)

    except ValueError as error:
        raise ValueError(
            f"{name} is not a valid date"
        ) from error


# ==========================================
# 2. CALCULATE STOCK AT ONE DATE
# ==========================================

def calculate_tree_stock(
    *,
    dbh_cm,
    height_m,
    wood_density_g_cm3,
    root_to_shoot_ratio,
    carbon_fraction
):

    agb = calculate_agb_chave2014(
        wood_density_g_cm3=wood_density_g_cm3,
        dbh_cm=dbh_cm,
        height_m=height_m
    )

    stock = calculate_carbon_stock(
        agb_kg=agb,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    return stock


# ==========================================
# 3. CALCULATE ANNUALIZED STOCK CHANGE
# ==========================================

def calculate_annual_stock_change(
    *,
    previous_date,
    current_date,
    previous_dbh_cm,
    previous_height_m,
    current_dbh_cm,
    current_height_m,
    wood_density_g_cm3,
    root_to_shoot_ratio,
    carbon_fraction
):

    start = parse_date(
        previous_date,
        "Previous date"
    )

    end = parse_date(
        current_date,
        "Current date"
    )

    if end <= start:
        raise ValueError(
            "Current date must be later "
            "than previous date"
        )

    previous_stock = calculate_tree_stock(
        dbh_cm=previous_dbh_cm,
        height_m=previous_height_m,
        wood_density_g_cm3=wood_density_g_cm3,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    current_stock = calculate_tree_stock(
        dbh_cm=current_dbh_cm,
        height_m=current_height_m,
        wood_density_g_cm3=wood_density_g_cm3,
        root_to_shoot_ratio=root_to_shoot_ratio,
        carbon_fraction=carbon_fraction
    )

    previous_co2 = previous_stock[
        "co2_stock_equivalent_kg_co2"
    ]

    current_co2 = current_stock[
        "co2_stock_equivalent_kg_co2"
    ]

    stock_change = (
        current_co2 - previous_co2
    )

    elapsed_days = (end - start).days

    # Use 365.25 days per year as a
    # documented annualization convention.
    elapsed_years = (
        elapsed_days / 365.25
    )

    annualized_change = (
        stock_change / elapsed_years
    )

    return {
        "previous_co2_stock_kg": previous_co2,
        "current_co2_stock_kg": current_co2,
        "stock_change_kg": stock_change,
        "elapsed_days": elapsed_days,
        "elapsed_years": elapsed_years,
        "annualized_stock_change_kg_co2_per_year": (
            annualized_change
        ),
        "net_removal_calculated": False,
        "model_status": "PROVISIONAL"
    }


# ==========================================
# 4. DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 11: ANNUAL STOCK CHANGE ==="
    )

    # Hypothetical measurements of
    # the same woody tree.

    result = calculate_annual_stock_change(
        previous_date="2025-11-18",
        current_date="2026-11-18",

        previous_dbh_cm=29.0,
        previous_height_m=11.8,

        current_dbh_cm=30.0,
        current_height_m=12.0,

        wood_density_g_cm3=0.60,
        root_to_shoot_ratio=0.20,
        carbon_fraction=0.47
    )

    print("\n=== PREVIOUS MEASUREMENT ===")

    print(
        "CO2-equivalent stock:",
        round(
            result["previous_co2_stock_kg"],
            2
        ),
        "kg CO2"
    )

    print("\n=== CURRENT MEASUREMENT ===")

    print(
        "CO2-equivalent stock:",
        round(
            result["current_co2_stock_kg"],
            2
        ),
        "kg CO2"
    )

    print("\n=== STOCK CHANGE ===")

    print(
        "Total stock change:",
        round(
            result["stock_change_kg"],
            2
        ),
        "kg CO2"
    )

    print(
        "Elapsed days:",
        result["elapsed_days"]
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

    print(
        "\nNet CO2 removal: NOT CALCULATED"
    )

    print(
        "Scientific approval: PENDING"
    )

    print(
        "\nSUCCESS: Stock change "
        "calculation completed"
    )


if __name__ == "__main__":
    main()
