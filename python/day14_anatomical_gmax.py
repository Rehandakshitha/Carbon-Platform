
"""
CARBON PLATFORM - DAY 14
STEP 3: ANATOMICAL MAXIMUM CONDUCTANCE

Research prototype based on the
Franks-Beerling diffusion approach.

Inputs:
- Stomatal density: stomata/mm2
- Maximum pore area: um2/stoma
- Pore depth: um

Output:
- Maximum conductance to water vapour:
  mol H2O/m2/s

IMPORTANT:
- Synthetic measurements only
- One leaf surface
- No species-specific calibration
- No verified CO2 removal estimates
"""

import math

from day14_medlyn_stomatal import (
    calculate_medlyn_conductance
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

# Approximate illustrative constants
# for air near 25 degrees Celsius.
# Fixed conditions, not temperature-adjusted.
WATER_DIFFUSIVITY_M2_S = 2.49e-5
MOLAR_VOLUME_M3_MOL = 0.0244


def validate_number(
    value,
    name,
    *,
    positive=False,
    minimum=None
):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(
            f"{name} must be numeric"
        )

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(
            f"{name} must be finite"
        )

    if positive and value <= 0:
        raise ValueError(
            f"{name} must be positive"
        )

    if minimum is not None and value < minimum:
        raise ValueError(
            f"{name} must be >= {minimum}"
        )

    return value


def calculate_anatomical_gmax(
    *,
    stomatal_density_per_mm2,
    max_pore_area_um2,
    pore_depth_um,
    provenance
):
    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are permitted"
        )

    density = validate_number(
        stomatal_density_per_mm2,
        "Stomatal density",
        minimum=0
    )

    area = validate_number(
        max_pore_area_um2,
        "Maximum pore area",
        positive=True
    )

    depth = validate_number(
        pore_depth_um,
        "Pore depth",
        positive=True
    )

    # Convert stomata/mm2 to stomata/m2.
    density_m2 = density * 1_000_000

    # Convert um2 to m2.
    area_m2 = area * 1e-12

    # Convert um to m.
    depth_m = depth * 1e-6

    # Maximum open pore fraction
    # of the specified leaf surface.
    pore_fraction = density_m2 * area_m2

    if not math.isfinite(pore_fraction):
        raise ValueError(
            "Invalid pore area fraction"
        )

    if pore_fraction > 1:
        raise ValueError(
            "Pore openings cannot exceed "
            "the entire leaf surface area"
        )

    # End correction accounts for
    # additional diffusion resistance
    # around the pore opening.
    end_correction_m = (
        math.pi / 2.0
    ) * math.sqrt(area_m2 / math.pi)

    diffusion_path_m = (
        depth_m + end_correction_m
    )

    # Anatomical maximum water-vapour
    # conductance (mol H2O/m2/s).
    gmax = (
        WATER_DIFFUSIVITY_M2_S
        / MOLAR_VOLUME_M3_MOL
        * density_m2
        * area_m2
        / diffusion_path_m
    )

    if not math.isfinite(gmax):
        raise ValueError(
            "Calculated gmax is not finite"
        )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "stomatal_density_per_mm2": density,
        "max_pore_area_um2": area,
        "pore_depth_um": depth,
        "open_pore_area_fraction": pore_fraction,
        "gmax_water_mol_m2_s": gmax,
        "gmax_water_mmol_m2_s": gmax * 1000,
        "gmax_co2_mol_m2_s": gmax / 1.6,
        "leaf_surface_scope": "SINGLE_SURFACE",
        "scientifically_approved": False,
        "calibrated": False,
        "fvcb_coupled": False,
        "net_removal_calculated": False
    }


def compare_medlyn_to_gmax(
    *,
    medlyn_result,
    anatomical_result
):
    if (
        not isinstance(medlyn_result, dict)
        or not isinstance(anatomical_result, dict)
    ):
        raise ValueError(
            "Both model results must "
            "be dictionaries"
        )

    if (
        medlyn_result.get("status")
        != "SYNTHETIC_DEMONSTRATION"
        or anatomical_result.get("status")
        != "SYNTHETIC_DEMONSTRATION"
    ):
        raise ValueError(
            "Expected synthetic model results"
        )

    medlyn_gsw = validate_number(
        medlyn_result["gsw_mol_h2o_m2_s"],
        "Medlyn conductance",
        minimum=0
    )

    gmax = validate_number(
        anatomical_result["gmax_water_mol_m2_s"],
        "Anatomical gmax",
        minimum=0
    )

    exceeds_limit = (
        medlyn_gsw > gmax + 1e-12
    )

    return {
        "status": (
            "EXCEEDS_ANATOMICAL_LIMIT"
            if exceeds_limit
            else "WITHIN_ANATOMICAL_LIMIT"
        ),
        "medlyn_gsw_mol_m2_s": medlyn_gsw,
        "anatomical_gmax_mol_m2_s": gmax,
        "exceeds_limit": exceeds_limit,
        "automatically_capped": False,
        "scientifically_approved": False
    }


def main():
    print(
        "=== DAY 14: ANATOMICAL GMAX MODEL ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    anatomy = calculate_anatomical_gmax(
        stomatal_density_per_mm2=200.0,
        max_pore_area_um2=20.0,
        pore_depth_um=10.0,
        provenance=SYNTHETIC
    )

    print("\n=== ANATOMICAL INPUTS ===")

    print(
        "Stomatal density:",
        anatomy["stomatal_density_per_mm2"],
        "stomata/mm2"
    )

    print(
        "Maximum pore area:",
        anatomy["max_pore_area_um2"],
        "um2"
    )

    print(
        "Pore depth:",
        anatomy["pore_depth_um"],
        "um"
    )

    print("\n=== MAXIMUM CONDUCTANCE ===")

    print(
        "gmax:",
        round(
            anatomy["gmax_water_mol_m2_s"], 6
        ),
        "mol H2O/m2/s"
    )

    print(
        "gmax:",
        round(
            anatomy["gmax_water_mmol_m2_s"], 3
        ),
        "mmol H2O/m2/s"
    )

    print("\n=== MEDLYN COMPARISON ===")

    medlyn = calculate_medlyn_conductance(
        net_assimilation_umol_m2_s=10.0,
        co2_surface_umol_mol=420.0,
        leaf_vpd_kpa=1.5,
        g0_mol_h2o_m2_s=0.01,
        g1_sqrt_kpa=4.0,
        provenance=SYNTHETIC
    )

    comparison = compare_medlyn_to_gmax(
        medlyn_result=medlyn,
        anatomical_result=anatomy
    )

    print(
        "Medlyn gsw:",
        round(
            comparison["medlyn_gsw_mol_m2_s"], 6
        )
    )

    print(
        "Anatomical gmax:",
        round(
            comparison["anatomical_gmax_mol_m2_s"], 6
        )
    )

    print(
        "Status:",
        comparison["status"]
    )

    print("\n=== DENSITY SENSITIVITY ===")

    for density in (100.0, 200.0, 300.0):
        result = calculate_anatomical_gmax(
            stomatal_density_per_mm2=density,
            max_pore_area_um2=20.0,
            pore_depth_um=10.0,
            provenance=SYNTHETIC
        )

        print(
            f"Density {density:.0f} -> "
            f"gmax "
            f"{result['gmax_water_mol_m2_s']:.6f}"
        )

    print("\nFvCB coupling: NOT IMPLEMENTED")
    print("Net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Anatomical gmax "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
