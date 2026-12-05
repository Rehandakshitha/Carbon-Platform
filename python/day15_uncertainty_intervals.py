
"""
CARBON PLATFORM - DAY 15
STEP 3: MONTE CARLO UNCERTAINTY INTERVALS

Calculates:
- Minimum and maximum
- Mean
- P5
- Median / P50
- P95

Uses the 1000-run synthetic Monte Carlo CSV.

IMPORTANT:
- Synthetic distributions only
- Not a validated confidence interval
- Not a verified CO2 removal estimate
- Results are before biomass losses
"""

import csv
import json
import math
from pathlib import Path
from statistics import fmean

import numpy as np

from day15_monte_carlo import (
    RESULT_COLUMN,
    SYNTHETIC,
    OUTPUT_DIRECTORY
)


CSV_PATH = (
    OUTPUT_DIRECTORY
    / "day15_monte_carlo_1000_runs.csv"
)

METADATA_PATH = (
    OUTPUT_DIRECTORY
    / "day15_monte_carlo_assumptions.json"
)

SUMMARY_PATH = (
    OUTPUT_DIRECTORY
    / "day15_uncertainty_summary.json"
)


# ==========================================
# 1. LOAD EXISTING SIMULATIONS
# ==========================================

def load_simulation_records(path):

    with Path(path).open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(
                "CSV has no header"
            )

        if RESULT_COLUMN not in reader.fieldnames:
            raise ValueError(
                "Required result column missing"
            )

        if "provenance" not in reader.fieldnames:
            raise ValueError(
                "Provenance column missing"
            )

        return list(reader)


# ==========================================
# 2. CALCULATE UNCERTAINTY SUMMARY
# ==========================================

def calculate_uncertainty_summary(records):

    if records is None:
        raise ValueError(
            "Simulation records are required"
        )

    rows = list(records)

    if not rows:
        raise ValueError(
            "No simulation records provided"
        )

    values = []

    for index, row in enumerate(rows, start=1):

        if not isinstance(row, dict):
            raise ValueError(
                f"Row {index} must be a dictionary"
            )

        if row.get("provenance") != SYNTHETIC:
            raise ValueError(
                f"Row {index} has invalid provenance"
            )

        if RESULT_COLUMN not in row:
            raise ValueError(
                f"Row {index} missing model output"
            )

        raw_value = row[RESULT_COLUMN]

        if isinstance(raw_value, bool):
            raise ValueError(
                f"Row {index} contains a boolean"
            )

        try:
            value = float(raw_value)
        except (TypeError, ValueError):
            raise ValueError(
                f"Row {index} contains "
                "a nonnumeric model output"
            )

        if not math.isfinite(value):
            raise ValueError(
                f"Row {index} contains "
                "a non-finite result"
            )

        if value < 0:
            raise ValueError(
                f"Row {index} contains "
                "negative synthetic stock growth"
            )

        values.append(value)

    # NumPy's linear percentile interpolation
    # is used consistently.
    p5, p50, p95 = np.percentile(
        values,
        [5, 50, 95],
        method="linear"
    )

    return {
        "status": "SYNTHETIC_UNCERTAINTY_DEMONSTRATION",
        "simulation_count": len(values),
        "metric": RESULT_COLUMN,
        "unit": "kg CO2-equivalent per modeled interval",
        "minimum": float(min(values)),
        "mean": float(fmean(values)),
        "p5": float(p5),
        "median": float(p50),
        "p95": float(p95),
        "maximum": float(max(values)),
        "percentile_method": "numpy_linear",
        "simulated_interval": "P5_to_P95",
        "percentile_interval_central_fraction": 0.90,
        "empirically_calibrated": False,
        "scientifically_approved": False,
        "validated_confidence_interval": False,
        "biomass_losses_included": False,
        "net_co2_removal_calculated": False
    }


# ==========================================
# 3. VERIFY MONTE CARLO METADATA
# ==========================================

def validate_run_metadata(metadata, n_records):

    if not isinstance(metadata, dict):
        raise ValueError(
            "Metadata must be a dictionary"
        )

    checks = {
        "status": SYNTHETIC,
        "n_runs": n_records,
        "output_metric": RESULT_COLUMN,
        "sampling_distribution": (
            "INDEPENDENT_UNIFORM"
        ),
        "net_co2_removal_calculated": False
    }

    for field, expected in checks.items():

        if metadata.get(field) != expected:
            raise ValueError(
                f"Metadata mismatch: {field}"
            )

    return True


# ==========================================
# 4. SAVE SUMMARY
# ==========================================

def save_uncertainty_summary(
    summary,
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
            summary,
            file,
            indent=2
        )

    return path


# ==========================================
# 5. MAIN
# ==========================================

def main():

    print(
        "=== DAY 15: UNCERTAINTY INTERVALS ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Input distributions: SYNTHETIC")

    records = load_simulation_records(
        CSV_PATH
    )

    with METADATA_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:
        metadata = json.load(file)

    validate_run_metadata(
        metadata,
        len(records)
    )

    summary = calculate_uncertainty_summary(
        records
    )

    print("\n=== SIMULATION SUMMARY ===")

    print(
        "Total runs:",
        summary["simulation_count"]
    )

    for label, key in (
        ("Minimum", "minimum"),
        ("Mean", "mean"),
        ("P5", "p5"),
        ("Median (P50)", "median"),
        ("P95", "p95"),
        ("Maximum", "maximum")
    ):
        print(
            f"{label}: "
            f"{summary[key]:.4f} kg CO2e"
        )

    print("\n=== INTERPRETATION ===")

    print(
        "P5-P95 describes the central "
        "90% of simulated outputs."
    )

    print(
        "This is NOT a validated "
        "confidence interval."
    )

    print(
        "Losses and net atmospheric "
        "CO2 removal: NOT CALCULATED"
    )

    path = save_uncertainty_summary(
        summary,
        SUMMARY_PATH
    )

    print("\nSummary saved:", path)

    print(
        "\nSUCCESS: Uncertainty percentile "
        "calculation completed"
    )


if __name__ == "__main__":
    main()
