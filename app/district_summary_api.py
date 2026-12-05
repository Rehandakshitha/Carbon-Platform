"""
CARBON PLATFORM - DAY 18
STEP 2: DISTRICT SUMMARY API

Read-only district statistics.

IMPORTANT:
- Day 17 synthetic trees are counted separately.
- Non-demo records are not automatically verified.
- Missing measurement coverage is not reported as 0%.
- CO2 values are NOT calculated or aggregated here.
"""

from fastapi import APIRouter, Depends, HTTPException

from app.advanced_validation import (
    readonly_cursor,
    DatabaseCheckUnavailable,
)
from app.workflow_api import get_actor
from app.workflow_service import Actor
from app.trees_api import require_registry_access


router = APIRouter(
    prefix="/api/district-summary",
    tags=["District Dashboard"],
)


# ==========================================
# 1. DISTRICT STATISTICS QUERY
# ==========================================

DISTRICT_SQL = """
WITH farm_counts AS (
    SELECT
        district_id,
        COUNT(*) AS farm_count
    FROM carbon.farms
    GROUP BY district_id
),

plot_counts AS (
    SELECT
        f.district_id,
        COUNT(*) AS plot_count
    FROM carbon.plots p
    JOIN carbon.farms f
        ON p.farm_id = f.farm_id
    GROUP BY f.district_id
),

tree_flags AS (
    SELECT
        f.district_id,
        t.tree_id,

        starts_with(
            COALESCE(t.tree_tag, ''),
            'DAY17_SYNTHETIC_MAP_'
        ) AS is_demo,

        (t.location IS NOT NULL) AS has_location,

        EXISTS (
            SELECT 1
            FROM carbon.measurements m
            WHERE m.tree_id = t.tree_id
        ) AS has_measurement,

        EXISTS (
            SELECT 1
            FROM carbon.results r
            JOIN carbon.model_runs mr
                ON r.model_run_id = mr.model_run_id
            WHERE r.tree_id = t.tree_id
              AND mr.run_status = 'completed'
        ) AS has_completed_result

    FROM carbon.trees t

    JOIN carbon.plots p
        ON t.plot_id = p.plot_id

    JOIN carbon.farms f
        ON p.farm_id = f.farm_id
),

tree_counts AS (
    SELECT
        district_id,

        COUNT(*) FILTER (
            WHERE is_demo
        ) AS demo_tree_count,

        COUNT(*) FILTER (
            WHERE NOT is_demo
        ) AS registered_tree_count,

        COUNT(*) FILTER (
            WHERE NOT is_demo
              AND has_location
        ) AS located_tree_count,

        COUNT(*) FILTER (
            WHERE NOT is_demo
              AND has_measurement
        ) AS measured_tree_count,

        COUNT(*) FILTER (
            WHERE NOT is_demo
              AND has_completed_result
        ) AS result_tree_count

    FROM tree_flags
    GROUP BY district_id
)

SELECT
    d.district_id,
    d.district_name,
    d.province,

    COALESCE(fc.farm_count, 0),
    COALESCE(pc.plot_count, 0),

    COALESCE(tc.demo_tree_count, 0),
    COALESCE(tc.registered_tree_count, 0),
    COALESCE(tc.located_tree_count, 0),
    COALESCE(tc.measured_tree_count, 0),
    COALESCE(tc.result_tree_count, 0)

FROM carbon.districts d

LEFT JOIN farm_counts fc
    ON d.district_id = fc.district_id

LEFT JOIN plot_counts pc
    ON d.district_id = pc.district_id

LEFT JOIN tree_counts tc
    ON d.district_id = tc.district_id

ORDER BY d.district_name
"""


# ==========================================
# 2. DISTRICT SPECIES MIX
# ==========================================

SPECIES_SQL = """
SELECT
    f.district_id,
    t.species_id,
    s.common_name,
    COUNT(*) AS tree_count

FROM carbon.trees t

JOIN carbon.plots p
    ON t.plot_id = p.plot_id

JOIN carbon.farms f
    ON p.farm_id = f.farm_id

JOIN carbon.species s
    ON t.species_id = s.species_id

WHERE NOT starts_with(
    COALESCE(t.tree_tag, ''),
    'DAY17_SYNTHETIC_MAP_'
)

GROUP BY
    f.district_id,
    t.species_id,
    s.common_name

ORDER BY
    f.district_id,
    tree_count DESC,
    s.common_name
"""


# ==========================================
# 3. COVERAGE CALCULATION
# ==========================================

def coverage_percentage(count, total):
    """
    Returns None when no registered trees exist.

    None = unavailable
    0.0 = measured coverage of zero
    """

    if total == 0:
        return None

    return round(
        count * 100.0 / total,
        1,
    )


# ==========================================
# 4. FORMAT DISTRICT
# ==========================================

def format_district(row):

    registered = int(row[6])
    located = int(row[7])
    measured = int(row[8])
    with_results = int(row[9])

    return {
        "district_id": row[0],
        "district_name": row[1],
        "province": row[2],

        "farm_count": int(row[3]),
        "plot_count": int(row[4]),

        "synthetic_demo_trees": int(row[5]),

        "non_demo_registered_trees": registered,

        "trees_with_coordinates": located,
        "trees_with_measurements": measured,

        "trees_with_completed_model_results": (
            with_results
        ),

        "coordinate_coverage_percent": (
            coverage_percentage(located, registered)
        ),

        "measurement_coverage_percent": (
            coverage_percentage(measured, registered)
        ),

        "model_result_availability_percent": (
            coverage_percentage(
                with_results,
                registered,
            )
        ),

        "species_mix": [],

        "co2_removal_kgco2e": None,

        "co2_status": "not_aggregated",
    }


# ==========================================
# 5. DISTRICT SUMMARY ENDPOINT
# ==========================================

@router.get("")
def get_district_summary(
    actor: Actor = Depends(get_actor),
):

    require_registry_access(actor)

    try:
        with readonly_cursor() as cursor:

            cursor.execute(DISTRICT_SQL)
            district_rows = cursor.fetchall()

            cursor.execute(SPECIES_SQL)
            species_rows = cursor.fetchall()

    except DatabaseCheckUnavailable as error:

        raise HTTPException(
            status_code=503,
            detail="District database unavailable",
        ) from error

    # Format district rows.

    districts = [
        format_district(row)
        for row in district_rows
    ]

    district_lookup = {
        item["district_id"]: item
        for item in districts
    }

    # Attach species breakdown.

    for row in species_rows:

        district_id = row[0]

        district = district_lookup.get(district_id)

        if district is None:
            continue

        district["species_mix"].append({
            "species_id": row[1],
            "species_name": row[2],
            "tree_count": int(row[3]),
        })

    # Calculate national registry totals.

    totals = {
        "farms": sum(
            d["farm_count"]
            for d in districts
        ),

        "plots": sum(
            d["plot_count"]
            for d in districts
        ),

        "synthetic_demo_trees": sum(
            d["synthetic_demo_trees"]
            for d in districts
        ),

        "non_demo_registered_trees": sum(
            d["non_demo_registered_trees"]
            for d in districts
        ),

        "trees_with_measurements": sum(
            d["trees_with_measurements"]
            for d in districts
        ),

        "trees_with_completed_model_results": sum(
            d["trees_with_completed_model_results"]
            for d in districts
        ),
    }

    return {
        "status": "ok",

        "district_count": len(districts),

        "totals": totals,

        "districts": districts,

        "data_notes": [
            "Day 17 synthetic tree records are excluded "
            "from non-demo tree statistics.",

            "Non-demo records are not automatically "
            "verified field observations.",

            "Coverage percentages use non-demo "
            "registered trees as the denominator.",

            "No CO2 removal totals are calculated "
            "by this endpoint.",

            "Third-party GHG measurements are "
            "not included in tree-removal totals.",
        ],

        "database_modified": False,
    }