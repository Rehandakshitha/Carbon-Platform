
"""
DAY 14 - SENSITIVITY ANALYSIS

Generates:
1. VPD sensitivity
2. Light sensitivity
3. Sensitivity CSV

Plots use synthetic input values.
"""

import csv
from pathlib import Path

from day14_integrated_leaf_model import (
    calculate_coupled_leaf
)


OUTPUT = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "processed"
)

OUTPUT.mkdir(
    parents=True,
    exist_ok=True
)

rows = []


def add_result(variable, value, result):

    rows.append({
        "variable": variable,
        "input_value": value,
        "status": result["status"],
        "net_assimilation_umol_m2_s": (
            result["net_assimilation_umol_m2_s"]
        ),
        "effective_gsw_mol_m2_s": (
            result["effective_gsw_mol_m2_s"]
        ),
        "gmax_limited": result["gmax_limited"]
    })


print("=== DAY 14: SENSITIVITY ANALYSIS ===")

vpd_values = [0.5, 1.0, 1.5, 2.0, 3.0]
vpd_assimilation = []

print("\n=== VPD SENSITIVITY ===")

for vpd in vpd_values:

    result = calculate_coupled_leaf(
        leaf_vpd_kpa=vpd
    )

    add_result("VPD_kPa", vpd, result)

    an = result[
        "net_assimilation_umol_m2_s"
    ]

    vpd_assimilation.append(an)

    print(
        f"VPD {vpd:.1f}: An = {an:.4f}"
    )


light_values = [
    0, 100, 300, 500, 800, 1200, 1800
]

light_assimilation = []

print("\n=== LIGHT SENSITIVITY ===")

for light in light_values:

    result = calculate_coupled_leaf(
        ppfd_umol_m2_s=light
    )

    add_result("PPFD_umol_m2_s", light, result)

    if result["coupling_converged"]:
        light_assimilation.append(
            result["net_assimilation_umol_m2_s"]
        )
    else:
        light_assimilation.append(None)

    print(
        f"PPFD {light}: "
        f"{result['status']}"
    )


csv_path = OUTPUT / "day14_leaf_sensitivity.csv"

with csv_path.open(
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

print("\nCSV saved:", csv_path)


# Matplotlib is optional.
try:
    import matplotlib.pyplot as plt

except ImportError:
    print(
        "\nMatplotlib not installed. "
        "CSV saved, plots skipped."
    )

else:

    plt.figure(figsize=(8, 5))

    plt.plot(
        vpd_values,
        vpd_assimilation,
        marker="o"
    )

    plt.xlabel("Leaf VPD (kPa)")
    plt.ylabel(
        "Net assimilation "
        "(umol CO2/m2/s)"
    )
    plt.title(
        "Synthetic VPD Sensitivity"
    )
    plt.grid(True)
    plt.tight_layout()

    vpd_path = (
        OUTPUT / "day14_vpd_sensitivity.png"
    )

    plt.savefig(
        vpd_path,
        dpi=160
    )
    plt.close()

    valid_light = [
        (light, an)
        for light, an in zip(
            light_values,
            light_assimilation
        )
        if an is not None
    ]

    plt.figure(figsize=(8, 5))

    plt.plot(
        [x for x, _ in valid_light],
        [y for _, y in valid_light],
        marker="o"
    )

    plt.xlabel(
        "PPFD (umol photons/m2/s)"
    )
    plt.ylabel(
        "Net assimilation "
        "(umol CO2/m2/s)"
    )
    plt.title(
        "Synthetic Light Sensitivity"
    )
    plt.grid(True)
    plt.tight_layout()

    light_path = (
        OUTPUT / "day14_light_sensitivity.png"
    )

    plt.savefig(
        light_path,
        dpi=160
    )
    plt.close()

    print("VPD plot saved:", vpd_path)
    print("Light plot saved:", light_path)


print(
    "\nSUCCESS: Sensitivity analysis completed"
)
