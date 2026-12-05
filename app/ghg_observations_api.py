
"""
CARBON PLATFORM - DAY 18
STEP 5.2: THIRD-PARTY GHG OBSERVATIONS API

Features:
- Read stored GHG measurements
- Filter by gas, measurement type and source
- Preserve original units and uncertainty
- Distinguish synthetic from third-party data
- Provide source and measurement counts

IMPORTANT:
- No unit conversions
- No CO2 removal calculations
- No assumed district-to-site mapping
- No database modifications
"""

from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from app.advanced_validation import (
    readonly_cursor,
    DatabaseCheckUnavailable,
)

from app.workflow_api import get_actor
from app.workflow_service import Actor
from app.trees_api import require_registry_access


# ==========================================
# 1. API ROUTER
# ==========================================

router = APIRouter(
    prefix="/api/ghg-observations",
    tags=["Third-Party GHG Observations"],
)


# ==========================================
# 2. FILTERS
# ==========================================

FILTER_SQL = """
WHERE
    (%s::text IS NULL OR gas = %s::text)

AND
    (
        %s::text IS NULL
        OR measurement_type = %s::text
    )

AND
    (
        %s::text IS NULL
        OR data_origin = %s::text
    )
"""


# ==========================================
# 3. DATABASE QUERIES
# ==========================================

COUNT_SQL = """
SELECT
    COUNT(*),
    COUNT(DISTINCT provider_id),
    COUNT(DISTINCT site_id)

FROM carbon.third_party_ghg_measurements
""" + FILTER_SQL


GROUP_SQL = """
SELECT
    provider_id,
    data_origin,
    gas,
    measurement_type,
    unit,
    COUNT(*) AS record_count

FROM carbon.third_party_ghg_measurements

""" + FILTER_SQL + """

GROUP BY
    provider_id,
    data_origin,
    gas,
    measurement_type,
    unit

ORDER BY
    record_count DESC,
    provider_id,
    gas,
    measurement_type
"""


RECORDS_SQL = """
SELECT
    measurement_id,
    provider_id,
    data_origin,
    site_id,
    measured_at,
    gas,
    measurement_type,
    value,
    unit,
    uncertainty,
    method,
    instrument_id,
    provider_version

FROM carbon.third_party_ghg_measurements

""" + FILTER_SQL + """

ORDER BY
    measured_at DESC,
    measurement_id DESC

LIMIT %s
OFFSET %s
"""


# ==========================================
# 4. FORMAT OBSERVATIONS
# ==========================================

def format_observation(row):
    """
    Decimal values are returned as strings
    to preserve database precision.
    """

    timestamp = row[4]

    return {
        "measurement_id": str(row[0]),

        "provider_id": row[1],
        "data_origin": row[2],

        "site_id": row[3],

        "measured_at": timestamp.isoformat(),

        "gas": row[5],

        "measurement_type": row[6],

        "value": str(row[7]),

        "unit": row[8],

        "uncertainty": str(row[9]),

        "method": row[10],

        "instrument_id": row[11],

        "provider_version": row[12],

        "is_synthetic": row[2] == "synthetic",

        "district_id": None,

        "district_mapping_verified": False,
    }


# ==========================================
# 5. FORMAT GROUPS
# ==========================================

def format_group(row):

    return {
        "provider_id": row[0],
        "data_origin": row[1],
        "gas": row[2],
        "measurement_type": row[3],
        "unit": row[4],
        "record_count": int(row[5]),
    }


# ==========================================
# 6. GET GHG OBSERVATIONS
# ==========================================

@router.get("")
def get_ghg_observations(

    gas: Literal[
        "CO2", "CH4", "N2O"
    ] | None = Query(default=None),

    measurement_type: Literal[
        "concentration", "flux"
    ] | None = Query(default=None),

    data_origin: Literal[
        "synthetic", "third_party"
    ] | None = Query(default=None),

    limit: int = Query(
        default=50,
        ge=1,
        le=200,
    ),

    offset: int = Query(
        default=0,
        ge=0,
    ),

    actor: Actor = Depends(get_actor),
):

    # Restrict to existing authorized roles.

    require_registry_access(actor)

    # Parameterized filters.
    # Never interpolate request values into SQL.

    parameters = (
        gas,
        gas,
        measurement_type,
        measurement_type,
        data_origin,
        data_origin,
    )

    try:

        with readonly_cursor() as cursor:

            # --------------------------------
            # Total matching measurements
            # --------------------------------

            cursor.execute(
                COUNT_SQL,
                parameters,
            )

            count_row = cursor.fetchone()

            # --------------------------------
            # Summary grouped by measurement
            # type and original unit
            # --------------------------------

            cursor.execute(
                GROUP_SQL,
                parameters,
            )

            group_rows = cursor.fetchall()

            # --------------------------------
            # Paginated observations
            # --------------------------------

            cursor.execute(
                RECORDS_SQL,
                parameters + (limit, offset),
            )

            observation_rows = cursor.fetchall()

    except DatabaseCheckUnavailable as error:

        raise HTTPException(
            status_code=503,
            detail="GHG database unavailable",
        ) from error

    total = int(count_row[0])

    groups = [
        format_group(row)
        for row in group_rows
    ]

    observations = [
        format_observation(row)
        for row in observation_rows
    ]

    synthetic_count = sum(
        group["record_count"]
        for group in groups
        if group["data_origin"] == "synthetic"
    )

    third_party_count = sum(
        group["record_count"]
        for group in groups
        if group["data_origin"] == "third_party"
    )

    return {
        "status": "ok",

        "filters": {
            "gas": gas,
            "measurement_type": measurement_type,
            "data_origin": data_origin,
        },

        "summary": {
            "total_matching_measurements": total,

            "matching_providers": int(count_row[1]),

            "matching_sites": int(count_row[2]),

            "synthetic_measurements": synthetic_count,

            "third_party_labelled_measurements": (
                third_party_count
            ),
        },

        "groups": groups,

        "observations": observations,

        "pagination": {
            "limit": limit,
            "offset": offset,

            "returned": len(observations),

            "has_more": (
                offset + len(observations) < total
            ),
        },

        "comparison": {
            "district_mapping_available": False,

            "direct_tree_co2_comparison_valid": False,

            "modelled_removal_kgco2e": None,

            "message": (
                "GHG concentrations and fluxes are "
                "displayed in their original units. "
                "No verified district mapping or "
                "equivalent tree-removal metric is "
                "available for direct comparison."
            ),
        },

        "data_notes": [
            (
                "Synthetic records are demonstration "
                "data, not independent observations."
            ),

            (
                "Data origin indicates the stored "
                "source classification, not proof "
                "of scientific verification."
            ),

            (
                "Concentrations and fluxes must not "
                "be summed together."
            ),

            (
                "GHG observation values are not "
                "equivalent to net tree CO2 removal."
            ),
        ],

        "database_modified": False,
    }
