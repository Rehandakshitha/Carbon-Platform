"""
CARBON PLATFORM - DAY 17
STEP 6.2: PER-TREE CO2 RESULTS API

Features:
- Read saved per-tree CO2 results
- Retrieve P5, median, P95 uncertainty values
- Include model version, tier and reporting period
- Show data quality and verification status
- Handle missing model results
- Distinguish synthetic demonstration trees

SECURITY:
- Authenticated access
- Read-only database transactions
- Parameterized SQL
- No database modifications

SCIENTIFIC LIMITATIONS:
- Results are read from existing database records
- This module does not calculate CO2 removal
- Model completion is not scientific verification
- Net removal is not necessarily annual absorption
"""

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.encoders import jsonable_encoder

from app.advanced_validation import (
    readonly_cursor,
    DatabaseCheckUnavailable
)

from app.workflow_api import get_actor

from app.workflow_service import Actor

from app.trees_api import require_registry_access


# ==========================================
# 1. API ROUTER
# ==========================================

router = APIRouter(
    prefix="/api/tree-results",
    tags=["Tree CO2 Results"]
)


# ==========================================
# 2. DATABASE QUERIES
# ==========================================

TREE_QUERY = """
SELECT
    tree_id,
    tree_tag
FROM carbon.trees
WHERE tree_id = %s
"""


RESULT_QUERY = """
SELECT
    r.result_id,
    r.model_run_id,

    mr.model_version,
    mr.tier,
    mr.run_status,
    mr.executed_at,

    r.period_start,
    r.period_end,

    r.net_removal_p05_kgco2e,
    r.net_removal_median_kgco2e,
    r.net_removal_p95_kgco2e,

    r.quality_score,
    r.verification_status,
    r.created_at

FROM carbon.results AS r

INNER JOIN carbon.model_runs AS mr
    ON r.model_run_id = mr.model_run_id

WHERE
    r.tree_id = %s

    AND mr.run_status = 'completed'

ORDER BY
    mr.executed_at DESC,
    r.created_at DESC,
    r.result_id DESC

LIMIT 1
"""


# ==========================================
# 3. FORMAT MODEL RESULTS
# ==========================================

def format_result(row):

    return jsonable_encoder({

        "result_id": row[0],

        "model_run_id": row[1],

        "model_version": row[2],

        "model_tier": row[3],

        "model_run_status": row[4],

        "model_executed_at": row[5],

        "period_start": row[6],

        "period_end": row[7],

        "uncertainty": {

            "p05_kgco2e": float(row[8]),

            "median_kgco2e": float(row[9]),

            "p95_kgco2e": float(row[10])

        },

        "quality_score": row[11],

        "verification_status": row[12],

        "result_created_at": row[13]

    })


# ==========================================
# 4. GET CO2 RESULTS FOR ONE TREE
# ==========================================

@router.get("/{tree_id}")
def get_tree_co2_result(
    tree_id: int,
    actor: Actor = Depends(get_actor)
):

    # --------------------------------------
    # Authentication and authorization
    # --------------------------------------

    require_registry_access(actor)

    if tree_id <= 0:

        raise HTTPException(
            status_code=422,
            detail="Tree ID must be positive"
        )

    # --------------------------------------
    # Read from PostgreSQL
    # --------------------------------------

    try:

        with readonly_cursor() as cursor:

            # Verify that tree exists.

            cursor.execute(
                TREE_QUERY,
                (tree_id,)
            )

            tree_record = cursor.fetchone()

            if tree_record is None:

                raise HTTPException(
                    status_code=404,
                    detail="Tree not found"
                )

            # Retrieve most recent result
            # from a completed model run.

            cursor.execute(
                RESULT_QUERY,
                (tree_id,)
            )

            result_record = cursor.fetchone()

    except DatabaseCheckUnavailable as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    # --------------------------------------
    # Identify synthetic demonstration trees
    # --------------------------------------

    tree_tag = tree_record[1]

    is_synthetic = bool(
        tree_tag
        and tree_tag.startswith(
            "DAY17_SYNTHETIC_MAP_"
        )
    )

    # --------------------------------------
    # No saved CO2 result
    # --------------------------------------

    if result_record is None:

        return {

            "status": "no_result",

            "tree_id": tree_id,

            "tree_tag": tree_tag,

            "is_synthetic_demo": is_synthetic,

            "model_result_available": False,

            "result": None,

            "message": (
                "No completed model-run result "
                "is stored for this tree."
            ),

            "database_modified": False

        }

    # --------------------------------------
    # Return saved result
    # --------------------------------------

    return {

        "status": "available",

        "tree_id": tree_id,

        "tree_tag": tree_tag,

        "is_synthetic_demo": is_synthetic,

        "model_result_available": True,

        "metric": {

            "name": "Net CO2e removal",

            "unit": "kgCO2e",

            "description": (
                "Modelled net CO2-equivalent removal "
                "over the specified reporting period. "
                "This is not automatically an annual "
                "absorption rate or total carbon stock."
            )

        },

        "result": format_result(
            result_record
        ),

        "scientific_note": (
            "The result is a model output. "
            "The stored verification status must "
            "be interpreted alongside supporting "
            "scientific evidence."
        ),

        "database_modified": False

    }