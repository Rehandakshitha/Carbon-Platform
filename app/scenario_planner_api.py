
"""
CARBON PLATFORM - DAY 18
STEP 4.3: HYPOTHETICAL SCENARIO PLANNER API

Reuses existing Day 12 model and demo presets.

Supported examples:
- Mango, Teak, Jackfruit
- Colombo, Kandy, Anuradhapura
- 1, 5, 10, 20-year growth intervals

SCIENTIFIC LIMITATIONS:
- Synthetic demonstration parameters only
- No calibration or scientific verification claimed
- Reports living-biomass CO2 stock CHANGE
- Does not calculate verified NET CO2 removal
- Does not calculate carbon credits

SECURITY:
- Authenticated roles
- Bounded tree counts
- No arbitrary formula inputs
- No PostgreSQL modifications
"""

import math
import sys

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from pydantic import BaseModel, Field

from app.workflow_api import get_actor
from app.workflow_service import Actor
from app.trees_api import require_registry_access


# ==========================================
# 1. LOAD EXISTING DAY 12 MODELS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_DIRECTORY = PROJECT_ROOT / "python"

# The existing Day 12 files use top-level imports
# of other Python files in the same directory.

if str(MODEL_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(MODEL_DIRECTORY))


from day12_district_scenarios import (
    SPECIES_DEMOS,
    DISTRICT_DEMOS,
    SYNTHETIC,
)

from day12_site_adjusted_growth import (
    calculate_site_adjusted_growth,
)


# ==========================================
# 2. CONFIGURATION
# ==========================================

router = APIRouter(
    prefix="/api/scenario-planner",
    tags=["Hypothetical Scenario Planner"],
)

PROJECTION_YEARS = (1, 5, 10, 20)

START_AGE_YEARS = 5.0

ROOT_TO_SHOOT_RATIO = 0.20

CARBON_FRACTION = 0.47


# ==========================================
# 3. INPUT MODEL
# ==========================================

class ScenarioRequest(BaseModel):

    district: str

    species: str

    number_of_trees: int = Field(
        ...,
        ge=1,
        le=100000,
    )


# ==========================================
# 4. AVAILABLE SCENARIO OPTIONS
# ==========================================

@router.get("/options")
def scenario_options(
    actor: Actor = Depends(get_actor),
):

    require_registry_access(actor)

    return {
        "status": "ok",

        "districts": sorted(
            DISTRICT_DEMOS.keys()
        ),

        "species": sorted(
            SPECIES_DEMOS.keys()
        ),

        "projection_years": list(
            PROJECTION_YEARS
        ),

        "start_age_years": START_AGE_YEARS,

        "parameter_status": (
            "SYNTHETIC_TEST_ONLY"
        ),

        "message": (
            "Only locations and species with "
            "existing Day 12 demonstration "
            "parameters are supported. "
            "Other districts need validated "
            "parameter sets before use."
        ),

        "database_modified": False,
    }


# ==========================================
# 5. VALIDATE MODEL OUTPUT
# ==========================================

def finite_number(value, field_name):

    try:
        result = float(value)

    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Model returned an invalid value "
            f"for {field_name}"
        )

    if not math.isfinite(result):
        raise ValueError(
            "Model returned a non-finite value "
            f"for {field_name}"
        )

    return result


# ==========================================
# 6. EXECUTE HYPOTHETICAL SCENARIO
# ==========================================

@router.post("/run")
def run_scenario(
    request: ScenarioRequest,
    actor: Actor = Depends(get_actor),
):

    require_registry_access(actor)

    # --------------------------------------
    # Validate supported demo parameters
    # --------------------------------------

    if request.district not in DISTRICT_DEMOS:

        raise HTTPException(
            status_code=422,
            detail=(
                "No existing synthetic model preset "
                "is available for this district."
            ),
        )

    if request.species not in SPECIES_DEMOS:

        raise HTTPException(
            status_code=422,
            detail=(
                "No existing synthetic growth preset "
                "is available for this species."
            ),
        )

    factors = DISTRICT_DEMOS[
        request.district
    ]

    parameters = SPECIES_DEMOS[
        request.species
    ]

    projections = []

    # --------------------------------------
    # Run existing Day 12 growth model
    # --------------------------------------

    try:

        for years in PROJECTION_YEARS:

            growth = calculate_site_adjusted_growth(

                start_age_years=START_AGE_YEARS,

                end_age_years=(
                    START_AGE_YEARS + years
                ),

                root_to_shoot_ratio=(
                    ROOT_TO_SHOOT_RATIO
                ),

                carbon_fraction=CARBON_FRACTION,

                factors=factors,

                growth_parameters_provenance=SYNTHETIC,

                factor_provenance=SYNTHETIC,

                **parameters,
            )

            per_tree_change = finite_number(
                growth["adjusted_co2_change_kg"],
                "adjusted_co2_change_kg",
            )

            modifier = finite_number(
                growth["environmental_modifier"],
                "environmental_modifier",
            )

            total_change = finite_number(
                per_tree_change
                * request.number_of_trees,
                "total_stock_change",
            )

            projections.append({

                "years_from_start": years,

                "start_age_years": START_AGE_YEARS,

                "end_age_years": (
                    START_AGE_YEARS + years
                ),

                "per_tree_living_stock_change_kgco2": (
                    round(per_tree_change, 4)
                ),

                "total_living_stock_change_kgco2": (
                    round(total_change, 4)
                ),

                "environmental_modifier": (
                    round(modifier, 4)
                ),

                "calibrated": bool(
                    growth.get("calibrated", False)
                ),

                "scientifically_approved": bool(
                    growth.get(
                        "scientifically_approved",
                        False,
                    )
                ),

                "net_removal_calculated": bool(
                    growth.get(
                        "net_removal_calculated",
                        False,
                    )
                ),
            })

    except (
        ValueError,
        TypeError,
        KeyError,
        OverflowError,
    ) as error:

        # Model failures should not be presented
        # as successful scientific estimates.

        raise HTTPException(
            status_code=503,
            detail=(
                "The demonstration model could "
                "not calculate this scenario."
            ),
        ) from error

    # --------------------------------------
    # Return explicitly labelled projections
    # --------------------------------------

    return {
        "status": "ok",

        "scenario_type": (
            "hypothetical_research_demonstration"
        ),

        "district": request.district,

        "species": request.species,

        "number_of_trees": (
            request.number_of_trees
        ),

        "model": {
            "source": (
                "day12_site_adjusted_growth"
            ),

            "parameters_provenance": SYNTHETIC,

            "start_age_years": START_AGE_YEARS,

            "root_to_shoot_ratio": (
                ROOT_TO_SHOOT_RATIO
            ),

            "carbon_fraction": CARBON_FRACTION,

            "scientific_status": (
                "synthetic_uncalibrated_prototype"
            ),
        },

        "metric": {
            "name": (
                "Change in living-biomass "
                "carbon stock expressed as CO2"
            ),

            "unit": "kgCO2",

            "is_net_removal": False,

            "is_carbon_credit": False,

            "is_verified": False,
        },

        "projections": projections,

        "warnings": [
            (
                "All environmental and growth "
                "parameters are synthetic "
                "demonstration assumptions."
            ),

            (
                "Results represent modelled "
                "living-biomass stock change, "
                "not verified net CO2 removal."
            ),

            (
                "Mortality, harvesting and other "
                "carbon losses are not accounted "
                "for in this endpoint."
            ),

            (
                "Multiplying the per-tree result "
                "assumes identical growth "
                "conditions for every tree."
            ),

            (
                "This scenario does not create "
                "or update real tree records."
            ),
        ],

        "database_modified": False,
    }
