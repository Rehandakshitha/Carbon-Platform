
"""
CARBON PLATFORM - DAY 14
STEP 5: COUPLED LEAF GAS EXCHANGE

Combines:
- FvCB photosynthesis
- Medlyn stomatal conductance
- Anatomical gmax

Solves:
FvCB_An(Ci) = gsc * (Cs - Ci)

where:
gsc = min(Medlyn_gsw, gmax) / 1.6

Units:
An: umol CO2 / m2 leaf / s
Ci, Cs: umol CO2 / mol air
gsw: mol H2O / m2 leaf / s

SYNTHETIC RESEARCH PROTOTYPE ONLY.

Assumptions:
- C3 leaf at reference temperature 25 C
- Constant leaf-surface CO2
- No leaf boundary-layer resistance
- Single stomatal leaf surface assumed
- No temperature response or TPU
- No annual carbon-removal calculation
"""

import math

from day14_fvcb_photosynthesis import (
    calculate_fvcb_photosynthesis
)

from day14_medlyn_stomatal import (
    calculate_medlyn_conductance
)

from day14_anatomical_gmax import (
    calculate_anatomical_gmax
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"

# Synthetic biochemical parameters.
FVCB_PARAMETERS = {
    "vcmax_umol_co2_m2_s": 80.0,
    "jmax_umol_electrons_m2_s": 150.0,
    "quantum_yield_electrons_per_photon": 0.24,
    "curvature_theta": 0.70,
    "gamma_star_umol_mol": 42.75,
    "kc_umol_mol": 404.9,
    "ko_umol_mol": 278400.0,
    "oxygen_umol_mol": 210000.0,
    "rd_umol_co2_m2_s": 1.5
}

G0 = 0.01
G1 = 4.0


def positive_finite(value, name, allow_zero=False):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
    ):
        raise ValueError(f"{name} must be numeric")

    number = float(value)

    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite")

    if allow_zero:
        valid = number >= 0
    else:
        valid = number > 0

    if not valid:
        raise ValueError(f"{name} is out of range")

    return number


def calculate_coupled_leaf(
    *,
    ppfd_umol_m2_s=1200.0,
    co2_surface_umol_mol=420.0,
    leaf_vpd_kpa=1.5,
    stomatal_density_per_mm2=200.0,
    max_pore_area_um2=20.0,
    pore_depth_um=10.0,
    provenance=SYNTHETIC
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic inputs are supported"
        )

    ppfd = positive_finite(
        ppfd_umol_m2_s,
        "PPFD",
        allow_zero=True
    )

    cs = positive_finite(
        co2_surface_umol_mol,
        "Surface CO2"
    )

    vpd = positive_finite(
        leaf_vpd_kpa,
        "Leaf VPD"
    )

    anatomy = calculate_anatomical_gmax(
        stomatal_density_per_mm2=(
            stomatal_density_per_mm2
        ),
        max_pore_area_um2=max_pore_area_um2,
        pore_depth_um=pore_depth_um,
        provenance=SYNTHETIC
    )

    gmax = anatomy["gmax_water_mol_m2_s"]

    if gmax < G0:
        raise ValueError(
            "Anatomical gmax is smaller than "
            "the assumed residual conductance g0"
        )

    def fvcb(ci):
        return calculate_fvcb_photosynthesis(
            ci_umol_mol=ci,
            ppfd_umol_photons_m2_s=ppfd,
            provenance=SYNTHETIC,
            **FVCB_PARAMETERS
        )

    # Check whether photosynthesis can
    # be positive at the leaf surface CO2.
    surface = fvcb(cs)

    if (
        surface["net_assimilation_umol_co2_m2_s"]
        <= 0
    ):
        return {
            "status": "NO_POSITIVE_NET_ASSIMILATION",
            "ci_umol_mol": None,
            "net_assimilation_umol_m2_s": (
                surface[
                    "net_assimilation_umol_co2_m2_s"
                ]
            ),
            "medlyn_gsw_mol_m2_s": None,
            "effective_gsw_mol_m2_s": None,
            "gmax_mol_m2_s": gmax,
            "gmax_limited": None,
            "co2_supply_umol_m2_s": None,
            "balance_residual_umol_m2_s": None,
            "coupling_converged": False,
            "scientifically_approved": False,
            "annual_removal_calculated": False
        }

    def evaluate(ci):

        result = fvcb(ci)

        an = result[
            "net_assimilation_umol_co2_m2_s"
        ]

        # Medlyn module only accepts
        # nonnegative assimilation.
        # During bisection, negative
        # trial assimilation uses g0.
        if an <= 0:
            medlyn_gsw = G0
        else:
            medlyn_result = (
                calculate_medlyn_conductance(
                    net_assimilation_umol_m2_s=an,
                    co2_surface_umol_mol=cs,
                    leaf_vpd_kpa=vpd,
                    g0_mol_h2o_m2_s=G0,
                    g1_sqrt_kpa=G1,
                    provenance=SYNTHETIC
                )
            )

            medlyn_gsw = medlyn_result[
                "gsw_mol_h2o_m2_s"
            ]

        effective_gsw = min(
            medlyn_gsw, gmax
        )

        gsc = effective_gsw / 1.6

        co2_supply = gsc * (cs - ci)

        residual = an - co2_supply

        return {
            "ci": ci,
            "an": an,
            "medlyn_gsw": medlyn_gsw,
            "effective_gsw": effective_gsw,
            "co2_supply": co2_supply,
            "residual": residual
        }

    # FvCB demand and diffusive supply
    # have opposite signs at the bounds
    # when a positive solution exists.
    lower_ci = 0.0
    upper_ci = cs

    # Bisection for a reproducible,
    # bounded numerical solution.
    for _ in range(80):

        midpoint = (
            lower_ci + upper_ci
        ) / 2.0

        trial = evaluate(midpoint)

        if trial["residual"] > 0:
            upper_ci = midpoint
        else:
            lower_ci = midpoint

    final_ci = (
        lower_ci + upper_ci
    ) / 2.0

    result = evaluate(final_ci)

    converged = (
        abs(result["residual"]) <= 1e-7
        and result["an"] > 0
    )

    if not converged:
        raise RuntimeError(
            "Coupled CO2 balance did not converge"
        )

    limited = (
        result["medlyn_gsw"] > gmax
    )

    return {
        "status": "COUPLED_SYNTHETIC_SUCCESS",
        "ppfd_umol_m2_s": ppfd,
        "co2_surface_umol_mol": cs,
        "leaf_vpd_kpa": vpd,
        "ci_umol_mol": final_ci,
        "net_assimilation_umol_m2_s": (
            result["an"]
        ),
        "medlyn_gsw_mol_m2_s": (
            result["medlyn_gsw"]
        ),
        "effective_gsw_mol_m2_s": (
            result["effective_gsw"]
        ),
        "gmax_mol_m2_s": gmax,
        "gmax_limited": limited,
        "co2_supply_umol_m2_s": (
            result["co2_supply"]
        ),
        "balance_residual_umol_m2_s": (
            result["residual"]
        ),
        "coupling_converged": True,
        "scientifically_approved": False,
        "temperature_response_implemented": False,
        "annual_removal_calculated": False
    }


def main():

    print(
        "=== DAY 14: INTEGRATED LEAF MODEL ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    result = calculate_coupled_leaf()

    print("\n=== COUPLED SOLUTION ===")

    for label, key in (
        ("Internal CO2", "ci_umol_mol"),
        (
            "Net assimilation",
            "net_assimilation_umol_m2_s"
        ),
        (
            "Medlyn conductance",
            "medlyn_gsw_mol_m2_s"
        ),
        (
            "Effective conductance",
            "effective_gsw_mol_m2_s"
        ),
        (
            "Anatomical gmax",
            "gmax_mol_m2_s"
        )
    ):
        print(
            f"{label}: {result[key]:.6f}"
        )

    print(
        "Anatomical limit active:",
        result["gmax_limited"]
    )

    print(
        "CO2 balance residual:",
        f"{result['balance_residual_umol_m2_s']:.10f}"
    )

    print(
        "Converged:",
        result["coupling_converged"]
    )

    print("\n=== VPD RESPONSE ===")

    for vpd in (0.5, 1.5, 3.0):
        test = calculate_coupled_leaf(
            leaf_vpd_kpa=vpd
        )

        print(
            f"VPD {vpd:.1f} kPa -> "
            f"An "
            f"{test['net_assimilation_umol_m2_s']:.6f}, "
            f"gmax limited: {test['gmax_limited']}"
        )

    print("\nAnnual CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: Integrated model "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
