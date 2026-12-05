
"""
CARBON PLATFORM - DAY 15
STEP 5: PARAMETER SENSITIVITY ANALYSIS

Methods:
1. One-at-a-time (OAT) sensitivity
2. Spearman rank correlation

Uses:
- Existing Day 12 growth model
- Day 15 Monte Carlo results

Creates:
- OAT sensitivity CSV
- Spearman correlation CSV
- Summary JSON
- Tornado-style chart
- Spearman correlation chart

SCIENTIFIC LIMITATIONS:
- All uncertainty ranges are synthetic
- Rankings depend on chosen ranges
- Spearman correlations are associations,
  not independent causal contributions
- Results are biomass stock changes
  before losses, NOT net CO2 removal
"""

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from day15_monte_carlo import (
    BASELINE,
    PARAMETER_RANGES,
    OUTPUT_DIRECTORY,
    RESULT_COLUMN,
    SYNTHETIC,
    predict_carbon_stock_change
)

from day15_uncertainty_intervals import (
    CSV_PATH,
    METADATA_PATH,
    load_simulation_records,
    validate_run_metadata
)


def finite_number(value, name):

    if isinstance(value, bool):
        raise ValueError(
            f"{name} cannot be boolean"
        )

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be numeric"
        )

    if not math.isfinite(number):
        raise ValueError(
            f"{name} must be finite"
        )

    return number


# ==========================================
# 1. ONE-AT-A-TIME SENSITIVITY
# ==========================================

def calculate_oat_sensitivity(
    baseline=None,
    ranges=None
):

    if baseline is None:
        baseline = dict(BASELINE)

    if ranges is None:
        ranges = dict(PARAMETER_RANGES)

    if set(baseline) != set(ranges):
        raise ValueError(
            "Baseline and range parameters "
            "must match"
        )

    base_output = predict_carbon_stock_change(
        baseline
    )

    if base_output <= 0:
        raise ValueError(
            "Positive baseline required "
            "for percentage calculations"
        )

    results = []

    for parameter, bounds in ranges.items():

        if len(bounds) != 2:
            raise ValueError(
                f"Invalid bounds: {parameter}"
            )

        low = finite_number(
            bounds[0],
            parameter + " lower bound"
        )

        high = finite_number(
            bounds[1],
            parameter + " upper bound"
        )

        baseline_value = finite_number(
            baseline[parameter],
            parameter + " baseline"
        )

        if low >= high:
            raise ValueError(
                f"Invalid range: {parameter}"
            )

        if not low <= baseline_value <= high:
            raise ValueError(
                f"Baseline outside range: {parameter}"
            )

        low_inputs = dict(baseline)
        high_inputs = dict(baseline)

        low_inputs[parameter] = low
        high_inputs[parameter] = high

        low_output = predict_carbon_stock_change(
            low_inputs
        )

        high_output = predict_carbon_stock_change(
            high_inputs
        )

        swing = abs(
            high_output - low_output
        )

        results.append({
            "parameter": parameter,
            "lower_input": low,
            "baseline_input": baseline_value,
            "upper_input": high,
            "lower_input_output_kg_co2eq": low_output,
            "upper_input_output_kg_co2eq": high_output,
            "absolute_output_swing_kg_co2eq": swing,
            "swing_percent_of_baseline": (
                100.0 * swing / base_output
            )
        })

    results.sort(
        key=lambda x: (
            -x["absolute_output_swing_kg_co2eq"],
            x["parameter"]
        )
    )

    return results


# ==========================================
# 2. SPEARMAN CORRELATIONS
# ==========================================

def calculate_spearman_sensitivity(records):

    rows = list(records)

    if len(rows) < 3:
        raise ValueError(
            "At least 3 simulation records required"
        )

    parameter_values = {
        name: []
        for name in PARAMETER_RANGES
    }

    outputs = []

    for index, row in enumerate(rows, start=1):

        if row.get("provenance") != SYNTHETIC:
            raise ValueError(
                f"Invalid provenance at row {index}"
            )

        if row.get(
            "scientifically_approved"
        ) in (True, "True", "true"):
            raise ValueError(
                "Unexpected scientific approval flag"
            )

        outputs.append(
            finite_number(
                row.get(RESULT_COLUMN),
                f"Output at row {index}"
            )
        )

        for parameter in PARAMETER_RANGES:

            parameter_values[parameter].append(
                finite_number(
                    row.get(parameter),
                    f"{parameter} at row {index}"
                )
            )

    output_series = pd.Series(outputs)
    output_ranks = output_series.rank()

    results = []

    for parameter, values in (
        parameter_values.items()
    ):

        series = pd.Series(values)

        if (
            series.nunique() < 2
            or output_series.nunique() < 2
        ):
            rho = 0.0
            constant_input_or_output = True

        else:
            rho = float(
                series.rank().corr(
                    output_ranks,
                    method="pearson"
                )
            )
            constant_input_or_output = False

        if not math.isfinite(rho):
            raise ValueError(
                "Non-finite Spearman correlation"
            )

        results.append({
            "parameter": parameter,
            "spearman_rho": rho,
            "absolute_spearman_rho": abs(rho),
            "constant_input_or_output": (
                constant_input_or_output
            )
        })

    results.sort(
        key=lambda x: (
            -x["absolute_spearman_rho"],
            x["parameter"]
        )
    )

    return results


# ==========================================
# 3. SAVE RESULTS AND PLOTS
# ==========================================

def save_sensitivity_outputs(
    oat_results,
    correlation_results,
    baseline_result,
    destination=OUTPUT_DIRECTORY
):

    destination = Path(destination)

    destination.mkdir(
        parents=True,
        exist_ok=True
    )

    oat_path = (
        destination
        / "day15_sensitivity_oat.csv"
    )

    spearman_path = (
        destination
        / "day15_sensitivity_spearman.csv"
    )

    summary_path = (
        destination
        / "day15_sensitivity_summary.json"
    )

    tornado_path = (
        destination
        / "day15_sensitivity_tornado.png"
    )

    correlation_chart_path = (
        destination
        / "day15_sensitivity_correlations.png"
    )

    for path, rows in (
        (oat_path, oat_results),
        (spearman_path, correlation_results)
    ):

        if not rows:
            raise ValueError(
                "Cannot save empty sensitivity results"
            )

        with path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=list(rows[0].keys())
            )

            writer.writeheader()
            writer.writerows(rows)

    summary = {
        "status": "SYNTHETIC_SENSITIVITY_ONLY",
        "baseline_kg_co2eq": baseline_result,
        "output_metric": RESULT_COLUMN,
        "parameter_count": len(oat_results),
        "oat_ranked": oat_results,
        "spearman_ranked": correlation_results,
        "input_ranges_calibrated": False,
        "scientifically_approved": False,
        "variance_decomposition_performed": False,
        "net_co2_removal_calculated": False
    }

    with summary_path.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            summary,
            file,
            indent=2
        )

    # ======================================
    # TORNADO-STYLE RANGE PLOT
    # ======================================

    ordered = list(
        reversed(oat_results)
    )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    for i, result in enumerate(ordered):

        a = result[
            "lower_input_output_kg_co2eq"
        ]

        b = result[
            "upper_input_output_kg_co2eq"
        ]

        ax.hlines(
            i,
            xmin=min(a, b),
            xmax=max(a, b),
            linewidth=5
        )

        ax.plot(
            a, i, marker="o"
        )

        ax.plot(
            b, i, marker="x"
        )

    ax.axvline(
        baseline_result,
        linestyle="--",
        label="Baseline"
    )

    ax.set_yticks(
        range(len(ordered))
    )

    ax.set_yticklabels(
        [r["parameter"] for r in ordered]
    )

    ax.set_xlabel(
        "Synthetic biomass stock increase "
        "(kg CO2e, before losses)"
    )

    ax.set_title(
        "Day 15: One-at-a-Time Sensitivity"
    )

    ax.legend()
    fig.tight_layout()
    fig.savefig(
        tornado_path,
        dpi=160
    )
    plt.close(fig)

    # ======================================
    # SPEARMAN CORRELATION PLOT
    # ======================================

    ordered_corr = list(
        reversed(correlation_results)
    )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    ax.barh(
        [r["parameter"] for r in ordered_corr],
        [
            r["spearman_rho"]
            for r in ordered_corr
        ]
    )

    ax.set_xlim(-1, 1)

    ax.set_xlabel(
        "Spearman rank correlation"
    )

    ax.set_title(
        "Day 15: Monte Carlo Input-Output "
        "Correlations"
    )

    ax.axvline(
        0,
        linestyle="--"
    )

    fig.tight_layout()
    fig.savefig(
        correlation_chart_path,
        dpi=160
    )
    plt.close(fig)

    return [
        oat_path,
        spearman_path,
        summary_path,
        tornado_path,
        correlation_chart_path
    ]


# ==========================================
# 4. MAIN
# ==========================================

def main():

    print(
        "=== DAY 15: PARAMETER SENSITIVITY ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Parameter ranges: SYNTHETIC")

    with METADATA_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:
        metadata = json.load(file)

    records = load_simulation_records(
        CSV_PATH
    )

    validate_run_metadata(
        metadata,
        len(records)
    )

    baseline_result = (
        predict_carbon_stock_change(BASELINE)
    )

    oat_results = calculate_oat_sensitivity()

    correlation_results = (
        calculate_spearman_sensitivity(records)
    )

    print("\n=== ONE-AT-A-TIME SENSITIVITY ===")

    print(
        "Baseline:",
        f"{baseline_result:.4f} kg CO2e"
    )

    for index, result in enumerate(
        oat_results, start=1
    ):

        print(
            f"{index}. {result['parameter']}: "
            f"swing "
            f"{result['absolute_output_swing_kg_co2eq']:.4f} "
            "kg CO2e"
        )

    print("\n=== SPEARMAN CORRELATIONS ===")

    for index, result in enumerate(
        correlation_results, start=1
    ):

        print(
            f"{index}. {result['parameter']}: "
            f"rho={result['spearman_rho']:.4f}"
        )

    paths = save_sensitivity_outputs(
        oat_results,
        correlation_results,
        baseline_result
    )

    print("\n=== FILES SAVED ===")

    for path in paths:
        print(path)

    print("\nVariance decomposition: NOT PERFORMED")
    print("Scientific calibration: PENDING")
    print("Net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Parameter sensitivity "
        "analysis completed"
    )


if __name__ == "__main__":
    main()
