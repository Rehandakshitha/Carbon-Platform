"""
CARBON PLATFORM - DAY 17
STEP 2: TREE REGISTRY API

Features:
- Read registered trees from PostgreSQL
- Show species and plot information
- Show latest available measurements
- Read tree coordinates from PostGIS
- Search and paginate records
- Return clear empty results
- Restrict access to authorized development roles

SECURITY:
- Read-only database transactions
- Parameterized SQL
- Server-side role checking
- No database modifications

This is a local prototype.
"""

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from fastapi.encoders import jsonable_encoder

from app.advanced_validation import (
    readonly_cursor,
    DatabaseCheckUnavailable
)

from app.workflow_api import get_actor

from app.workflow_service import Actor


router = APIRouter(
    prefix="/api/trees",
    tags=["Trees Module"]
)


# ==========================================
# 1. ACCESS CONTROL
# ==========================================

REGISTRY_ROLES = {
    "field_officer",
    "admin",
    "auditor"
}


def require_registry_access(actor):

    if not isinstance(actor, Actor):
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    if actor.role not in REGISTRY_ROLES:
        raise HTTPException(
            status_code=403,
            detail=(
                "Tree registry access "
                "is not permitted for this role"
            )
        )


# ==========================================
# 2. SHARED SQL QUERIES
# ==========================================

TREE_COLUMNS = """
    t.tree_id,
    t.tree_tag,
    t.tree_status,
    t.planted_on,
    t.approximate_age_years,

    t.plot_id,
    p.plot_code,

    t.species_id,
    s.common_name,
    s.scientific_name,
    s.identity_status,

    latest.measurement_id,
    latest.measured_at,
    latest.dbh_cm,
    latest.height_m,

    CASE
        WHEN t.location IS NOT NULL
         AND ST_SRID(t.location) > 0
         AND ST_GeometryType(t.location) = 'ST_Point'
        THEN ST_Y(ST_Transform(t.location, 4326))
        ELSE NULL
    END AS latitude,

    CASE
        WHEN t.location IS NOT NULL
         AND ST_SRID(t.location) > 0
         AND ST_GeometryType(t.location) = 'ST_Point'
        THEN ST_X(ST_Transform(t.location, 4326))
        ELSE NULL
    END AS longitude
"""


TREE_JOINS = """
FROM carbon.trees AS t

LEFT JOIN carbon.plots AS p
    ON t.plot_id = p.plot_id

LEFT JOIN carbon.species AS s
    ON t.species_id = s.species_id

LEFT JOIN LATERAL (
    SELECT
        m.measurement_id,
        m.measured_at,
        m.dbh_cm,
        m.height_m
    FROM carbon.measurements AS m
    WHERE m.tree_id = t.tree_id
    ORDER BY
        m.measured_at DESC,
        m.measurement_id DESC
    LIMIT 1
) AS latest ON TRUE
"""


SEARCH_FILTER = """
WHERE (
    %s = ''
    OR strpos(
        lower(COALESCE(t.tree_tag, '')),
        lower(%s)
    ) > 0
    OR strpos(
        lower(COALESCE(s.common_name, '')),
        lower(%s)
    ) > 0
    OR strpos(
        lower(COALESCE(p.plot_code, '')),
        lower(%s)
    ) > 0
)
"""


# ==========================================
# 3. FORMAT DATABASE RECORD
# ==========================================

def format_tree(row):

    location = None

    if (
        row[15] is not None
        and row[16] is not None
    ):
        location = {
            "latitude": float(row[15]),
            "longitude": float(row[16])
        }

    latest_measurement = None

    if row[11] is not None:
        latest_measurement = {
            "measurement_id": row[11],
            "measured_at": row[12],
            "dbh_cm": row[13],
            "height_m": row[14]
        }

    result = {
        "tree_id": row[0],
        "tree_tag": row[1],
        "tree_status": row[2],
        "planted_on": row[3],
        "approximate_age_years": row[4],

        "plot": {
            "plot_id": row[5],
            "plot_code": row[6]
        },

        "species": {
            "species_id": row[7],
            "common_name": row[8],
            "scientific_name": row[9],
            "identity_status": row[10]
        },

        "latest_measurement": latest_measurement,

        "location": location
    }

    return jsonable_encoder(result)


# ==========================================
# 4. LIST REGISTERED TREES
# ==========================================

@router.get("")
def list_trees(
    search: str = Query(
        default="",
        max_length=80
    ),
    limit: int = Query(
        default=25,
        ge=1,
        le=100
    ),
    offset: int = Query(
        default=0,
        ge=0
    ),
    actor: Actor = Depends(get_actor)
):

    require_registry_access(actor)

    search = search.strip()

    parameters = (
        search,
        search,
        search,
        search
    )

    count_query = (
        "SELECT COUNT(*) "
        + TREE_JOINS
        + SEARCH_FILTER
    )

    data_query = (
        "SELECT "
        + TREE_COLUMNS
        + TREE_JOINS
        + SEARCH_FILTER
        + """
        ORDER BY t.tree_id
        LIMIT %s
        OFFSET %s
        """
    )

    try:

        with readonly_cursor() as cursor:

            cursor.execute(
                count_query,
                parameters
            )

            total = cursor.fetchone()[0]

            cursor.execute(
                data_query,
                parameters + (limit, offset)
            )

            records = cursor.fetchall()

    except DatabaseCheckUnavailable as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    return {
        "status": "ok",
        "source": "postgresql",
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            format_tree(row)
            for row in records
        ]
    }


# ==========================================
# 5. GET ONE TREE
# ==========================================

@router.get("/{tree_id}")
def get_tree(
    tree_id: int,
    actor: Actor = Depends(get_actor)
):

    require_registry_access(actor)

    if tree_id <= 0:

        raise HTTPException(
            status_code=422,
            detail="Tree ID must be positive"
        )

    query = (
        "SELECT "
        + TREE_COLUMNS
        + TREE_JOINS
        + """
        WHERE t.tree_id = %s
        """
    )

    try:

        with readonly_cursor() as cursor:

            cursor.execute(
                query,
                (tree_id,)
            )

            record = cursor.fetchone()

    except DatabaseCheckUnavailable as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    if record is None:

        raise HTTPException(
            status_code=404,
            detail="Tree not found"
        )

    return {
        "status": "ok",
        "tree": format_tree(record)
    }