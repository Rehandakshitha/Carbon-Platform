
"""
CARBON PLATFORM - DAY 12
STEP 5: INTEGRATED DISTRICT SCENARIOS

Demonstrates the model pipeline for:
3 species x 3 districts = 9 scenarios.

IMPORTANT:
- District and species names are real.
- Growth coefficients are SYNTHETIC.
- Environmental factors are SYNTHETIC.
- Loss quantities are SYNTHETIC.
- No district climate-to-growth calibration.
- No scientific ranking of districts.
- No verified net CO2 removal.

Reads district CSV only.
Does NOT modify files or PostgreSQL.
"""

import csv
from pathlib import Path

from day12_site_adjusted_growth import (
    calculate_site_adjusted_growth
)

from day12_carbon_losses import (
    calculate_living_biomass_accounting
)


ROOT = Path(__file__).resolve().parent.parent

DISTRICT_FILE = (
    ROOT
    / "data"
    / "districts"
    / "district_master_v7_climatology_provisional.csv"
)

SYNTHETIC = "SYNTHETIC_TEST_ONLY"


# Fictional example parameters.
# NOT actual species growth coefficients.
SPECIES_DEMOS = {
    "Mango": {
        "max_agb_kg": 1000.0,
        "growth_rate_per_year": 0.10,
        "shape_parameter": 2.0,
    },
    "Teak": {
        "max_agb_kg": 1050.0,
        "growth_rate_per_year": 0.09,
        "shape_parameter": 2.0,
    },
    "Jackfruit": {
        "max_agb_kg": 950.0,
        "growth_rate_per_year": 0.11,
        "shape_parameter": 2.0,
    },
}


# These are fictional site profiles.
# They are NOT calculated from actual
# district rainfall, temperature or soil.
DISTRICT_DEMOS = {
    "Colombo": {
        "light": 0.95,
        "temperature": 1.00,
        "water": 0.85,
        "soil": 0.90,
        "stress": 0.90,
    },
    "Kandy": {
        "light": 1.00,
        "temperature": 0.95,
        "water": 0.90,
        "soil": 0.95,
        "stress": 0.90,
    },
    "Anuradhapura": {
        "light": 0.90,
        "temperature": 0.95,
        "water": 0.80,
        "soil": 0.85,
        "stress": 0.90,
    },
}


# Fictional biomass-pool transfers.
LOSSES_DEMO = {
    "mortality": 5.0,
    "pruning": 4.0,
    "harvest": 8.0,
    "fire": 2.0,
}


def load_districts():

    if not DISTRICT_FILE.is_file():
        raise FileNotFoundError(
            f"District CSV missing: {DISTRICT_FILE}"
        )

    with DISTRICT_FILE.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError(
            "District dataset is empty"
        )

    available = {
        row["district_name"].strip(): row
        for row in rows
    }

    missing = (
        set(DISTRICT_DEMOS) - set(available)
    )

    if missing:
        raise ValueError(
            f"Districts missing from CSV: {missing}"
        )

    return available


def run_scenarios():

    # District data is used only to
    # verify labels in this demonstration.
    load_districts()

    results = []

    for species, params in SPECIES_DEMOS.items():

        for district, factors in (
            DISTRICT_DEMOS.items()
        ):

            growth = calculate_site_adjusted_growth(
                start_age_years=5,
                end_age_years=6,
                root_to_shoot_ratio=0.20,
                carbon_fraction=0.47,
                factors=factors,
                growth_parameters_provenance=SYNTHETIC,
                factor_provenance=SYNTHETIC,
                **params
            )

            accounting = (
                calculate_living_biomass_accounting(
                    start_co2_stock_kg=(
                        growth["start_co2_stock_kg"]
                    ),
                    gross_co2_stock_change_kg=(
                        growth[
                            "adjusted_co2_change_kg"
                        ]
                    ),
                    elapsed_years=1.0,
                    losses_kg_co2=LOSSES_DEMO,
                    provenance=SYNTHETIC
                )
            )

            results.append({
                "species": species,
                "district": district,
                "modifier": growth[
                    "environmental_modifier"
                ],
                "starting_stock": accounting[
                    "start_stock_kg_co2"
                ],
                "gross_change": accounting[
                    "gross_stock_change_kg_co2"
                ],
                "total_losses": accounting[
                    "total_losses_kg_co2"
                ],
                "ending_stock": accounting[
                    "end_stock_after_losses_kg_co2"
                ],
                "change_after_losses": accounting[
                    "stock_change_after_losses_kg_co2"
                ],
                "status": "SYNTHETIC_ONLY",
                "calibrated": False,
                "net_removal_calculated": False
            })

    return results


def main():

    print(
        "=== DAY 12: DISTRICT SCENARIOS ==="
    )

    districts = load_districts()

    print("\nDistrict CSV records:", len(districts))
    print("Species scenarios:", len(SPECIES_DEMOS))
    print("District scenarios:", len(DISTRICT_DEMOS))

    print("\nScientific status: NOT APPROVED")
    print("All numerical model inputs: SYNTHETIC")
    print("District calibration: NOT COMPLETED")

    results = run_scenarios()

    print("\n=== NINE SYNTHETIC SCENARIOS ===")

    for index, row in enumerate(results, 1):

        print(
            f"\nScenario {index}: "
            f"{row['species']} - {row['district']}"
        )

        print(
            "  Combined modifier:",
            round(row["modifier"], 6)
        )

        print(
            "  Growth-related stock change:",
            round(row["gross_change"], 2),
            "kg CO2"
        )

        print(
            "  Biomass-pool losses:",
            round(row["total_losses"], 2),
            "kg CO2"
        )

        print(
            "  Stock change after losses:",
            round(
                row["change_after_losses"], 2
            ),
            "kg CO2"
        )

    print("\n=== FINAL REPORT ===")

    print("Scenarios completed:", len(results))

    print(
        "Synthetic:",
        sum(
            row["status"] == "SYNTHETIC_ONLY"
            for row in results
        )
    )

    print(
        "Scientifically calibrated:",
        sum(row["calibrated"] for row in results)
    )

    print(
        "Net removals calculated:",
        sum(
            row["net_removal_calculated"]
            for row in results
        )
    )

    print("\nNo actual district comparison is valid.")

    print(
        "\nSUCCESS: Integrated scenario "
        "demonstrations completed"
    )


if __name__ == "__main__":
    main()
