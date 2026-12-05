
"""
CARBON PLATFORM - DAY 14
STEP 2: MEDLYN STOMATAL CONDUCTANCE

Equation:
gsw = g0 + 1.6 * (1 + g1 / sqrt(VPD)) * (An / Cs)

Inputs:
An: umol CO2 / m2 leaf / second
Cs: umol CO2 / mol air (approximately ppm)
VPD: kPa
g0: mol H2O / m2 leaf / second
g1: sqrt(kPa)

Output:
gsw: mol H2O / m2 leaf / second

IMPORTANT:
- Synthetic input values only
- Parameters are not species-calibrated
- No anatomical gmax constraint yet
- No coupling to the FvCB model yet
- Not an annual CO2 removal estimate
"""

import math


SYNTHETIC = "SYNTHETIC_TEST_ONLY"


def validate_number(
    value,
    name,
    *,
    minimum=None,
    strictly_positive=False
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

    if strictly_positive and value <= 0:
        raise ValueError(
            f"{name} must be greater than zero"
        )

    if minimum is not None and value < minimum:
        raise ValueError(
            f"{name} must be >= {minimum}"
        )

    return value


def calculate_medlyn_conductance(
    *,
    net_assimilation_umol_m2_s,
    co2_surface_umol_mol,
    leaf_vpd_kpa,
    g0_mol_h2o_m2_s,
    g1_sqrt_kpa,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are supported"
        )

    assimilation = validate_number(
        net_assimilation_umol_m2_s,
        "Net assimilation",
        minimum=0.0
    )

    co2 = validate_number(
        co2_surface_umol_mol,
        "Leaf-surface CO2",
        strictly_positive=True
    )

    vpd = validate_number(
        leaf_vpd_kpa,
        "Leaf VPD",
        strictly_positive=True
    )

    g0 = validate_number(
        g0_mol_h2o_m2_s,
        "Residual conductance",
        minimum=0.0
    )

    g1 = validate_number(
        g1_sqrt_kpa,
        "Medlyn g1 parameter",
        minimum=0.0
    )

    # Ratio of assimilation rate to
    # CO2 mole fraction.
    #
    # umol CO2/m2/s divided by
    # umol CO2/mol air gives
    # mol air/m2/s.
    assimilation_co2_ratio = (
        assimilation / co2
    )

    vpd_response = (
        1.0 + g1 / math.sqrt(vpd)
    )

    photosynthesis_conductance = (
        1.6
        * vpd_response
        * assimilation_co2_ratio
    )

    gsw = g0 + photosynthesis_conductance

    if not all(
        math.isfinite(value)
        for value in (
            assimilation_co2_ratio,
            vpd_response,
            photosynthesis_conductance,
            gsw
        )
    ):
        raise ValueError(
            "Calculation produced "
            "a non-finite value"
        )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "net_assimilation_umol_m2_s": assimilation,
        "co2_surface_umol_mol": co2,
        "leaf_vpd_kpa": vpd,
        "g0_mol_h2o_m2_s": g0,
        "g1_sqrt_kpa": g1,
        "vpd_response_factor": vpd_response,
        "gsw_mol_h2o_m2_s": gsw,
        "gsw_mmol_h2o_m2_s": gsw * 1000.0,
        "provenance": provenance,
        "scientifically_approved": False,
        "calibrated": False,
        "gmax_applied": False,
        "fvcb_coupled": False,
        "net_co2_removal_calculated": False
    }


def main():

    print(
        "=== DAY 14: MEDLYN STOMATAL MODEL ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    result = calculate_medlyn_conductance(
        net_assimilation_umol_m2_s=10.0,
        co2_surface_umol_mol=420.0,
        leaf_vpd_kpa=1.5,
        g0_mol_h2o_m2_s=0.01,
        g1_sqrt_kpa=4.0,
        provenance=SYNTHETIC
    )

    print("\n=== INPUTS ===")

    print(
        "Net assimilation:",
        result["net_assimilation_umol_m2_s"],
        "umol CO2/m2/s"
    )

    print(
        "Leaf-surface CO2:",
        result["co2_surface_umol_mol"],
        "umol/mol"
    )

    print(
        "Leaf VPD:",
        result["leaf_vpd_kpa"],
        "kPa"
    )

    print(
        "g0:",
        result["g0_mol_h2o_m2_s"]
    )

    print(
        "g1:",
        result["g1_sqrt_kpa"],
        "sqrt(kPa)"
    )

    print("\n=== STOMATAL CONDUCTANCE ===")

    print(
        "VPD response:",
        round(result["vpd_response_factor"], 6)
    )

    print(
        "Conductance:",
        round(result["gsw_mol_h2o_m2_s"], 6),
        "mol H2O/m2/s"
    )

    print(
        "Conductance:",
        round(result["gsw_mmol_h2o_m2_s"], 3),
        "mmol H2O/m2/s"
    )

    print("\n=== VPD SENSITIVITY CHECK ===")

    for test_vpd in (0.5, 1.5, 3.0):

        test = calculate_medlyn_conductance(
            net_assimilation_umol_m2_s=10.0,
            co2_surface_umol_mol=420.0,
            leaf_vpd_kpa=test_vpd,
            g0_mol_h2o_m2_s=0.01,
            g1_sqrt_kpa=4.0,
            provenance=SYNTHETIC
        )

        print(
            f"VPD {test_vpd:.1f} kPa -> "
            f"gsw {test['gsw_mol_h2o_m2_s']:.6f}"
        )

    print("\ngmax constraint: NOT APPLIED")
    print("FvCB coupling: NOT IMPLEMENTED")
    print("Annual net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Medlyn model "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
