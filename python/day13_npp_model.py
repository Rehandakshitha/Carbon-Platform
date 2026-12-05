
"""
CARBON PLATFORM - DAY 13
STEP 3: NET PRIMARY PRODUCTIVITY

Calculates:

NPP = GPP * Carbon Use Efficiency

Autotrophic respiration = GPP - NPP

Units:
GPP: g C / m2 / day
NPP: g C / m2 / day
Respiration: g C / m2 / day

IMPORTANT:
- Synthetic demonstration only.
- CUE is not calibrated.
- No annual biomass estimate.
- No atmospheric net CO2 removal.
- No double subtraction of respiration.
"""

import math

from day13_lue_gpp import (
    calculate_lue_gpp
)


SYNTHETIC = "SYNTHETIC_TEST_ONLY"


# ==========================================
# 1. VALIDATE NUMERIC VALUES
# ==========================================

def validate_numeric(value, name):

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

    return value


# ==========================================
# 2. CALCULATE NPP
# ==========================================

def calculate_npp_from_gpp(
    *,
    gpp_g_c_m2_day,
    carbon_use_efficiency,
    provenance
):

    if provenance != SYNTHETIC:
        raise ValueError(
            "Only synthetic demonstration "
            "inputs are supported"
        )

    gpp = validate_numeric(
        gpp_g_c_m2_day,
        "GPP"
    )

    cue = validate_numeric(
        carbon_use_efficiency,
        "Carbon use efficiency"
    )

    if gpp < 0:
        raise ValueError(
            "GPP cannot be negative"
        )

    if not 0 <= cue <= 1:
        raise ValueError(
            "CUE must be between 0 and 1"
        )

    # Net Primary Productivity
    npp = gpp * cue

    # Simplified autotrophic respiration
    respiration = gpp - npp

    if not all(
        math.isfinite(v)
        for v in (npp, respiration)
    ):
        raise ValueError(
            "Calculation produced "
            "a non-finite result"
        )

    return {
        "status": "SYNTHETIC_DEMONSTRATION",
        "gpp_g_c_m2_day": gpp,
        "carbon_use_efficiency": cue,
        "autotrophic_respiration_g_c_m2_day": (
            respiration
        ),
        "npp_g_c_m2_day": npp,
        "npp_kg_c_m2_day": npp / 1000.0,
        "scientifically_approved": False,
        "calibrated": False,
        "annual_biomass_calculated": False,
        "net_removal_calculated": False
    }


# ==========================================
# 3. INTEGRATED DEMONSTRATION
# ==========================================

def main():

    print(
        "=== DAY 13: GPP AND NPP MODEL ==="
    )

    print("\nScientific status: NOT APPROVED")
    print("Inputs: SYNTHETIC")

    # Reuse our Step 2 LUE calculation.
    gpp_result = calculate_lue_gpp(
        par_mj_m2_day=8.0,
        fapar=0.60,
        epsilon_max_g_c_per_mj_apar=1.20,
        temperature_scalar=0.90,
        water_scalar=0.85,
        provenance=SYNTHETIC
    )

    daily_gpp = gpp_result[
        "gpp_g_c_m2_day"
    ]

    # Synthetic CUE: NOT species-calibrated.
    result = calculate_npp_from_gpp(
        gpp_g_c_m2_day=daily_gpp,
        carbon_use_efficiency=0.50,
        provenance=SYNTHETIC
    )

    print("\n=== LIGHT-USE EFFICIENCY ===")

    print(
        "Daily GPP:",
        round(result["gpp_g_c_m2_day"], 4),
        "g C/m2/day"
    )

    print("\n=== CARBON USE EFFICIENCY ===")

    print(
        "CUE:",
        result["carbon_use_efficiency"]
    )

    print("\n=== PRODUCTIVITY RESULTS ===")

    print(
        "Autotrophic respiration:",
        round(
            result[
                "autotrophic_respiration_g_c_m2_day"
            ],
            4
        ),
        "g C/m2/day"
    )

    print(
        "Daily NPP:",
        round(result["npp_g_c_m2_day"], 4),
        "g C/m2/day"
    )

    print(
        "Daily NPP:",
        round(result["npp_kg_c_m2_day"], 7),
        "kg C/m2/day"
    )

    print("\nAnnual biomass: NOT CALCULATED")
    print("Annual net CO2 removal: NOT CALCULATED")

    print(
        "\nSUCCESS: GPP and NPP "
        "demonstration completed"
    )


if __name__ == "__main__":
    main()
