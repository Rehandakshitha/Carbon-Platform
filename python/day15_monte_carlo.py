
"""
CARBON PLATFORM - DAY 15
STEP 2: MONTE CARLO SIMULATION

Purpose:
Run the existing Day 12 growth model
repeatedly with synthetic uncertain inputs.

Default runs: 1000

Output:
- 1000 sampled input combinations
- Corresponding living-biomass CO2-equivalent
  stock changes before losses
- CSV containing all simulations
- JSON recording simulation assumptions

IMPORTANT:
All distributions are SYNTHETIC.
They are not derived from field observations.
They are NOT validated confidence ranges.
This is NOT annual net atmospheric CO2 removal.
"""

import csv
import json
import math
import random
from pathlib import Path
from statistics import mean

from day12_site_adjusted_growth import (
    calculate_site_adjusted_growth
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIRECTORY = (
    PROJECT_ROOT / "data" / "processed"
)

RESULT_COLUMN = (
    "living_biomass_stock_increase_kg_co2eq_before_losses"
)

SEED = 20261125

# ==========================================
# 1. SYNTHETIC UNCERTAINTY DISTRIBUTIONS
# ==========================================
#
# Every parameter is independently sampled
# from a uniform distribution.
#
# The ranges are illustrative software-test
# assumptions, NOT field-calibrated ranges.
#
# All calculations use a fictional tree.

PARAMETER_RANGES = {
    "max_agb_kg": (900.0, 1100.0),
    "growth_rate_per_year": (0.08, 0.12),
    "shape_parameter": (1.8, 2.2),
    "root_to_shoot_ratio": (0.15, 0.25),
    "carbon_fraction": (0.44, 0.50),
    "light": (0.85, 1.05),
    "temperature": (0.90, 1.10),
    "water": (0.70, 1.00),
    "soil": (0.80, 1.00),
    "stress": (0.75, 1.00)
}

# Baseline matches our earlier synthetic
# Day 12 growth demonstration.

BASELINE = {
    "max_agb_kg": 1000.0,
    "growth_rate_per_year": 0.10,
    "shape_parameter": 2.0,
    "root_to_shoot_ratio": 0.20,
    "carbon_fraction": 0.47,
    "light": 0.95,
    "temperature": 1.00,
    "water": 0.85,
    "soil": 0.90,
    "stress": 0.90
}

ENVIRONMENTAL_FACTORS = (
    "light",
    "temperature",
    "water",
    "soil",
    "stress"
)


# ==========================================
# 2. SAMPLE SYNTHETIC PARAMETERS
# ==========================================

def sample_parameters(rng):

    return {
        parameter: rng.uniform(low, high)
        for parameter, (low, high)
        in PARAMETER_RANGES.items()
    }


# ==========================================
# 3. REUSE DAY 12 MODEL
# ==========================================

def predict_carbon_stock_change(parameters):

    factors = {
        name: parameters[name]
        for name in ENVIRONMENTAL_FACTORS
    }

    result = calculate_site_adjusted_growth(
        start_age_years=5,
        end_age_years=6,
        max_agb_kg=parameters["max_agb_kg"],
        growth_rate_per_year=(
            parameters["growth_rate_per_year"]
        ),
        shape_parameter=(
            parameters["shape_parameter"]
        ),
        root_to_shoot_ratio=(
            parameters["root_to_shoot_ratio"]
        ),
        carbon_fraction=(
            parameters["carbon_fraction"]
        ),
        factors=factors,
        growth_parameters_provenance=SYNTHETIC,
        factor_provenance=SYNTHETIC
    )

    change = result[
        "adjusted_co2_change_kg"
    ]

    if (
        isinstance(change, bool)
        or not isinstance(change, (int, float))
        or not math.isfinite(change)
    ):
        raise ValueError(
            "Model returned an invalid "
            "carbon stock change"
        )

    if change < 0:
        raise ValueError(
            "Unexpected negative growth "
            "in synthetic demonstration"
        )

    return float(change)


# ==========================================
# 4. RUN MONTE CARLO SIMULATION
# ==========================================

def run_monte_carlo(
    n_runs=1000,
    seed=SEED
):

    if (
        isinstance(n_runs, bool)
        or not isinstance(n_runs, int)
        or not 1 <= n_runs <= 100000
    ):
        raise ValueError(
            "n_runs must be an integer "
            "between 1 and 100000"
        )

    if (
        isinstance(seed, bool)
        or not isinstance(seed, int)
    ):
        raise ValueError(
            "seed must be an integer"
        )

    rng = random.Random(seed)

    records = []

    for run_number in range(1, n_runs + 1):

        parameters = sample_parameters(rng)

        carbon_change = (
            predict_carbon_stock_change(parameters)
        )

        record = {
            "run_number": run_number,
            **parameters,
            RESULT_COLUMN: carbon_change,
            "provenance": SYNTHETIC,
            "scientifically_approved": False,
            "net_co2_removal_calculated": False
        }

        records.append(record)

    return records


# ==========================================
# 5. SAVE CSV AND METADATA
# ==========================================

def save_results(records):

    if not records:
        raise ValueError(
            "No simulation records to save"
        )

    OUTPUT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    csv_path = (
        OUTPUT_DIRECTORY
        / "day15_monte_carlo_1000_runs.csv"
    )

    with csv_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)

    metadata_path = (
        OUTPUT_DIRECTORY
        / "day15_monte_carlo_assumptions.json"
    )

    metadata = {
        "status": "SYNTHETIC_TEST_ONLY",
        "n_runs": len(records),
        "random_seed": SEED,
        "start_age_years": 5,
        "end_age_years": 6,
        "sampling_distribution": (
            "INDEPENDENT_UNIFORM"
        ),
        "parameter_ranges": {
            name: list(bounds)
            for name, bounds
            in PARAMETER_RANGES.items()
        },
        "model": (
            "day12_site_adjusted_growth"
        ),
        "output_metric": RESULT_COLUMN,
        "losses_included": False,
        "wood_density_sampled": False,
        "calibrated": False,
        "scientifically_approved": False,
        "net_co2_removal_calculated": False,
        "notes": (
            "All ranges are hypothetical. "
            "They do not represent empirical "
            "parameter uncertainty."
        )
    }

    with metadata_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=2
        )

    return csv_path, metadata_path


# ==========================================
# 6. MAIN PROGRAM
# ==========================================

def main():

    print(
        "=== DAY 15: MONTE CARLO SIMULATION ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Input distributions: SYNTHETIC")
    print("Random seed:", SEED)

    print("\n=== BASELINE MODEL ===")

    baseline_result = (
        predict_carbon_stock_change(BASELINE)
    )

    print(
        "Baseline stock increase:",
        round(baseline_result, 4),
        "kg CO2 equivalent"
    )

    print("\n=== RUNNING SIMULATIONS ===")

    records = run_monte_carlo(
        n_runs=1000,
        seed=SEED
    )

    values = [
        record[RESULT_COLUMN]
        for record in records
    ]

    print(
        "Simulations completed:",
        len(records)
    )

    print("\n=== PRELIMINARY RESULTS ===")

    print(
        "Minimum:",
        round(min(values), 4)
    )

    print(
        "Maximum:",
        round(max(values), 4)
    )

    print(
        "Mean:",
        round(mean(values), 4)
    )

    print(
        "\nThese are synthetic stock-change "
        "outputs before mortality, harvest "
        "or other losses."
    )

    csv_path, metadata_path = save_results(
        records
    )

    print("\n=== FILES SAVED ===")

    print("CSV:", csv_path)
    print("Metadata:", metadata_path)

    print("\nScientific calibration: PENDING")
    print("Net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: 1000 Monte Carlo "
        "simulations completed"
    )


if __name__ == "__main__":
    main()
