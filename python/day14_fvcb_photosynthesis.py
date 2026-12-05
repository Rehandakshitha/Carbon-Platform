
"""
CARBON PLATFORM - DAY 14
STEP 4: FvCB PHOTOSYNTHESIS MODEL

Simplified C3 leaf photosynthesis prototype.

Calculates:
1. Electron transport rate (J)
2. Rubisco-limited assimilation (Ac)
3. Electron-transport-limited assimilation (Aj)
4. Net leaf CO2 assimilation (An)

An = min(Ac, Aj) - Rd

All inputs are synthetic.

ASSUMPTIONS:
- Reference temperature: 25 degrees C
- Intercellular CO2 (Ci) is provided
- No temperature-response functions yet
- No triose phosphate limitation
- No mesophyll-conductance limitation
- Not coupled to Medlyn or gmax
- Not an annual CO2 removal estimate
"""

import math


SYNTHETIC = "SYNTHETIC_TEST_ONLY"


def validate_number(
    value,
    name,
    *,
    minimum=0.0,
    strictly_positive=False,
    maximum=None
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

    if value < minimum:
        raise ValueError(
            f"{name} must be >= {minimum}"
        )

    if maximum is not None and value > maximum:
        raise ValueError(
            f"{name} must be <= {maximum}"
        )

    return value


def calculate_fvcb_photosynthesis(
    *,
    ci_umol_mol,
    ppfd_umol_photons_m2_s,
    vcmax_umol_co2_m2_s,
    jmax_umol_electrons_m2_s,
    quantum_yield_electrons_per_photon,
    curvature_theta,
    gamma_star_umol_mol,
    kc_umol_mol,
    ko_umol_mol,
    oxygen_umol_mol,
    rd_umol_co2_m2_s,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are supported"
        )

    ci = validate_number(
        ci_umol_mol, "Intercellular CO2"
    )

    ppfd = validate_number(
        ppfd_umol_photons_m2_s,
        "Leaf PPFD"
    )

    vcmax = validate_number(
        vcmax_umol_co2_m2_s,
        "Vcmax"
    )

    jmax = validate_number(
        jmax_umol_electrons_m2_s,
        "Jmax"
    )

    alpha = validate_number(
        quantum_yield_electrons_per_photon,
        "Effective quantum yield",
        strictly_positive=True,
        maximum=1.0
    )

    theta = validate_number(
        curvature_theta,
        "Curvature theta",
        strictly_positive=True,
        maximum=1.0
    )

    gamma = validate_number(
        gamma_star_umol_mol,
        "CO2 compensation point",
        strictly_positive=True
    )

    kc = validate_number(
        kc_umol_mol,
        "Rubisco CO2 constant",
        strictly_positive=True
    )

    ko = validate_number(
        ko_umol_mol,
        "Rubisco oxygen constant",
        strictly_positive=True
    )

    oxygen = validate_number(
        oxygen_umol_mol,
        "Oxygen mole fraction",
        maximum=1_000_000
    )

    rd = validate_number(
        rd_umol_co2_m2_s,
        "Day respiration"
    )

    # ======================================
    # 1. LIGHT-DRIVEN ELECTRON TRANSPORT
    # ======================================

    light_term = alpha * ppfd
    total_term = light_term + jmax

    discriminant = (
        total_term ** 2
        - 4.0 * theta * light_term * jmax
    )

    if not math.isfinite(discriminant):
        raise ValueError(
            "Electron transport calculation "
            "is not finite"
        )

    # Avoid negative floating-point roundoff
    # and use the stable smaller-root form.
    discriminant = max(0.0, discriminant)

    denominator_j = (
        total_term + math.sqrt(discriminant)
    )

    if denominator_j == 0:
        electron_transport = 0.0
    else:
        electron_transport = (
            2.0 * light_term * jmax
            / denominator_j
        )

    # ======================================
    # 2. RUBISCO-LIMITED ASSIMILATION
    # ======================================

    effective_kc = (
        kc * (1.0 + oxygen / ko)
    )

    ac = (
        vcmax * (ci - gamma)
        / (ci + effective_kc)
    )

    # ======================================
    # 3. ELECTRON-TRANSPORT LIMITATION
    # ======================================

    aj = (
        electron_transport
        * (ci - gamma)
        / (4.0 * (ci + 2.0 * gamma))
    )

    # ======================================
    # 4. NET PHOTOSYNTHESIS
    # ======================================

    if ac <= aj:
        limiting_process = "RUBISCO"
    else:
        limiting_process = "ELECTRON_TRANSPORT"

    gross_assimilation = min(ac, aj)

    net_assimilation = (
        gross_assimilation - rd
    )

    if not all(
        math.isfinite(v)
        for v in (
            electron_transport,
            ac,
            aj,
            gross_assimilation,
            net_assimilation
        )
    ):
        raise ValueError(
            "Photosynthesis calculation "
            "produced a non-finite result"
        )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "reference_temperature_c": 25.0,
        "ci_umol_mol": ci,
        "ppfd_umol_photons_m2_s": ppfd,
        "electron_transport_umol_electrons_m2_s": (
            electron_transport
        ),
        "ac_umol_co2_m2_s": ac,
        "aj_umol_co2_m2_s": aj,
        "gross_assimilation_umol_co2_m2_s": (
            gross_assimilation
        ),
        "rd_umol_co2_m2_s": rd,
        "net_assimilation_umol_co2_m2_s": (
            net_assimilation
        ),
        "limiting_process": limiting_process,
        "scientifically_approved": False,
        "calibrated": False,
        "temperature_response_implemented": False,
        "tpu_limitation_implemented": False,
        "medlyn_coupled": False,
        "gmax_applied": False,
        "annual_net_removal_calculated": False
    }


def main():

    print(
        "=== DAY 14: FvCB PHOTOSYNTHESIS ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")
    print("Reference temperature: 25 C")

    # Illustrative C3 leaf parameters.
    # Not assigned to a real species.
    result = calculate_fvcb_photosynthesis(
        ci_umol_mol=280.0,
        ppfd_umol_photons_m2_s=1200.0,
        vcmax_umol_co2_m2_s=80.0,
        jmax_umol_electrons_m2_s=150.0,
        quantum_yield_electrons_per_photon=0.24,
        curvature_theta=0.70,
        gamma_star_umol_mol=42.75,
        kc_umol_mol=404.9,
        ko_umol_mol=278400.0,
        oxygen_umol_mol=210000.0,
        rd_umol_co2_m2_s=1.5,
        provenance=SYNTHETIC
    )

    print("\n=== PHOTOSYNTHESIS RESULTS ===")

    for label, key in (
        (
            "Electron transport J",
            "electron_transport_umol_electrons_m2_s"
        ),
        ("Rubisco-limited Ac", "ac_umol_co2_m2_s"),
        ("Electron-limited Aj", "aj_umol_co2_m2_s"),
        (
            "Net assimilation An",
            "net_assimilation_umol_co2_m2_s"
        )
    ):
        print(
            f"{label}: {result[key]:.6f}"
        )

    print(
        "Limiting process:",
        result["limiting_process"]
    )

    print("\n=== LIGHT SENSITIVITY ===")

    for ppfd in (0.0, 100.0, 500.0, 1200.0):

        light_result = calculate_fvcb_photosynthesis(
            ci_umol_mol=280.0,
            ppfd_umol_photons_m2_s=ppfd,
            vcmax_umol_co2_m2_s=80.0,
            jmax_umol_electrons_m2_s=150.0,
            quantum_yield_electrons_per_photon=0.24,
            curvature_theta=0.70,
            gamma_star_umol_mol=42.75,
            kc_umol_mol=404.9,
            ko_umol_mol=278400.0,
            oxygen_umol_mol=210000.0,
            rd_umol_co2_m2_s=1.5,
            provenance=SYNTHETIC
        )

        print(
            f"PPFD {ppfd:.0f} -> "
            f"An "
            f"{light_result['net_assimilation_umol_co2_m2_s']:.6f}"
        )

    print("\nMedlyn coupling: NOT IMPLEMENTED")
    print("Anatomical gmax: NOT APPLIED")
    print("Temperature response: NOT IMPLEMENTED")
    print("Annual CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: FvCB photosynthesis "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
