"""
CARBON PLATFORM - DAY 17
STEP 5.1: TREE LOCATION MAP API

Purpose:
- Read tree locations from PostGIS
- Return latitude and longitude
- Include tree, species and plot details
- Identify Day 17 synthetic demo records
- Restrict access by role

SECURITY:
- Read-only database access
- Parameterized SQL
- Server-side authentication
- Limited response size
- Invalid coordinates excluded

No INSERT, UPDATE or DELETE operations.
Local development prototype only.
"""

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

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
    prefix="/api/tree-map",
    tags=["Trees Location Map"]
)


# ==========================================
# 2. LOCATION FILTER
# ==========================================

VALID_LOCATION_FILTER = """
WHERE
    t.location IS NOT NULL

    AND NOT ST_IsEmpty(t.location)

    AND ST_IsValid(t.location)

    AND ST_SRID(t.location) = 4326

    AND ST_Y(t.location)
        BETWEEN -90 AND 90

    AND ST_X(t.location)
        BETWEEN -180 AND 180
"""


# ==========================================
# 3. MAP POINT FORMATTER
# ==========================================

def format_map_point(row):

    tree_tag = row[1]

    is_synthetic = bool(
        tree_tag
        and tree_tag.startswith(
            "DAY17_SYNTHETIC_MAP_"
        )
    )

    return {
        "tree_id": row[0],
        "tree_tag": tree_tag,
        "tree_status": row[2],

        "plot_id": row[3],
        "plot_code": row[4],

        "species_id": row[5],
        "species_name": row[6],

        "latitude": float(row[7]),
        "longitude": float(row[8]),

        "is_synthetic_demo": is_synthetic
    }


# ==========================================
# 4. GET TREE MAP LOCATIONS
# ==========================================

@router.get("")
def get_tree_map(
    limit: int = Query(
        default=500,
        ge=1,
        le=1000
    ),
    actor: Actor = Depends(get_actor)
):

    # Only authorized registry roles
    # may access tree coordinates.

    require_registry_access(actor)

    # --------------------------------------
    # Count trees with usable coordinates
    # --------------------------------------

    count_query = (
        """
        SELECT COUNT(*)
        FROM carbon.trees AS t
        """
        + VALID_LOCATION_FILTER
    )

    # --------------------------------------
    # Retrieve geographic tree locations
    # --------------------------------------

    map_query = (
        """
        SELECT
            t.tree_id,
            t.tree_tag,
            t.tree_status,

            t.plot_id,
            p.plot_code,

            t.species_id,
            s.common_name,

            ST_Y(t.location) AS latitude,
            ST_X(t.location) AS longitude

        FROM carbon.trees AS t

        LEFT JOIN carbon.plots AS p
            ON t.plot_id = p.plot_id

        LEFT JOIN carbon.species AS s
            ON t.species_id = s.species_id
        """
        + VALID_LOCATION_FILTER
        + """
        ORDER BY t.tree_id

        LIMIT %s
        """
    )

    # --------------------------------------
    # Read from PostgreSQL
    # --------------------------------------

    try:

        with readonly_cursor() as cursor:

            cursor.execute(
                count_query
            )

            total_locations = (
                cursor.fetchone()[0]
            )

            cursor.execute(
                map_query,
                (limit,)
            )

            rows = cursor.fetchall()

    except DatabaseCheckUnavailable as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    # --------------------------------------
    # Format map points
    # --------------------------------------

    points = [
        format_map_point(row)
        for row in rows
    ]

    return {
        "status": "ok",
        "source": "postgresql_postgis",

        "coordinate_system": "EPSG:4326",

        "total_locations": total_locations,
        "returned_locations": len(points),

        "limit": limit,

        "truncated": (
            total_locations > len(points)
        ),

        "points": points,

        "database_modified": False
    }