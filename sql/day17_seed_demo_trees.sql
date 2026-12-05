-- ==========================================
-- CARBON PLATFORM - DAY 17
-- SYNTHETIC TREE DATA FOR UI TESTING
-- ==========================================
--
-- LOCAL DEVELOPMENT ONLY
--
-- Creates 5 demonstration trees.
-- Uses existing demo plot ID 1.
-- Does not modify existing tree records.
-- No measurements or CO2 results are created.
--
-- Demo tree status: unknown
-- Demo tags: DAY17_SYNTHETIC_MAP_*
--
-- ==========================================

BEGIN;

-- ==========================================
-- 1. CHECK THE DEMO PLOT AND SPECIES
-- ==========================================

DO $$
DECLARE
    demo_boundary geometry;
    available_species integer;
BEGIN

    SELECT boundary
    INTO demo_boundary
    FROM carbon.plots
    WHERE plot_id = 1
      AND plot_code = 'DAY9_DEMO_PLOT';

    IF NOT FOUND THEN
        RAISE EXCEPTION
            'Expected demonstration plot not found';
    END IF;

    IF demo_boundary IS NULL
       OR ST_IsEmpty(demo_boundary) THEN
        RAISE EXCEPTION
            'Demonstration plot has no usable boundary';
    END IF;

    IF ST_SRID(demo_boundary) <> 4326 THEN
        RAISE EXCEPTION
            'Expected plot boundary SRID 4326';
    END IF;

    IF ST_GeometryType(demo_boundary)
       NOT IN ('ST_Polygon', 'ST_MultiPolygon') THEN
        RAISE EXCEPTION
            'Demo plot boundary must be a polygon';
    END IF;

    IF NOT ST_IsValid(demo_boundary) THEN
        RAISE EXCEPTION
            'Demo plot boundary geometry is invalid';
    END IF;

    IF ST_Area(demo_boundary) <= 0 THEN
        RAISE EXCEPTION
            'Demo plot boundary has no area';
    END IF;

    SELECT COUNT(*)
    INTO available_species
    FROM carbon.species
    WHERE species_id IN (1, 2, 3, 5);

    IF available_species <> 4 THEN
        RAISE EXCEPTION
            'One or more required demo species are missing';
    END IF;

    RAISE NOTICE
        'Preflight checks passed';

END
$$;


-- ==========================================
-- 2. GENERATE 5 SYNTHETIC TREE LOCATIONS
-- ==========================================

WITH demo_plot AS (

    SELECT
        plot_id,
        boundary
    FROM carbon.plots
    WHERE plot_id = 1
      AND plot_code = 'DAY9_DEMO_PLOT'

),

generated_points AS (

    SELECT
        p.plot_id,
        dp.geom AS location,
        dp.path[1] AS point_number

    FROM demo_plot p

    CROSS JOIN LATERAL ST_DumpPoints(
        ST_GeneratePoints(
            p.boundary,
            5,
            2026
        )
    ) AS dp

),

demo_species (
    point_number,
    species_id,
    tree_tag
) AS (

    VALUES

    (1, 1::bigint, 'DAY17_SYNTHETIC_MAP_001'),
    (2, 2::bigint, 'DAY17_SYNTHETIC_MAP_002'),
    (3, 3::bigint, 'DAY17_SYNTHETIC_MAP_003'),
    (4, 5::bigint, 'DAY17_SYNTHETIC_MAP_004'),
    (5, 1::bigint, 'DAY17_SYNTHETIC_MAP_005')

)

INSERT INTO carbon.trees (

    plot_id,
    species_id,
    tree_tag,
    location,
    tree_status

)

SELECT

    p.plot_id,
    s.species_id,
    s.tree_tag,
    p.location,
    'unknown'

FROM generated_points p

JOIN demo_species s
    ON p.point_number = s.point_number

ON CONFLICT (tree_tag)
DO NOTHING;


-- ==========================================
-- 3. VERIFY ALL 5 DEMO TREES EXIST
-- ==========================================

DO $$
DECLARE
    valid_count integer;
BEGIN

    SELECT COUNT(*)
    INTO valid_count
    FROM carbon.trees
    WHERE tree_tag IN (
        'DAY17_SYNTHETIC_MAP_001',
        'DAY17_SYNTHETIC_MAP_002',
        'DAY17_SYNTHETIC_MAP_003',
        'DAY17_SYNTHETIC_MAP_004',
        'DAY17_SYNTHETIC_MAP_005'
    )
    AND plot_id = 1
    AND tree_status = 'unknown'
    AND location IS NOT NULL;

    IF valid_count <> 5 THEN
        RAISE EXCEPTION
            'Expected 5 valid synthetic trees, found %',
            valid_count;
    END IF;

END
$$;

COMMIT;


-- ==========================================
-- 4. DISPLAY DEMO RECORDS
-- ==========================================

SELECT

    t.tree_id,
    t.tree_tag,
    s.common_name,
    t.tree_status,

    ROUND(
        ST_Y(t.location)::numeric,
        6
    ) AS latitude,

    ROUND(
        ST_X(t.location)::numeric,
        6
    ) AS longitude,

    ST_Within(
        t.location,
        p.boundary
    ) AS inside_demo_plot

FROM carbon.trees t

JOIN carbon.species s
    ON t.species_id = s.species_id

JOIN carbon.plots p
    ON t.plot_id = p.plot_id

WHERE t.tree_tag IN (
    'DAY17_SYNTHETIC_MAP_001',
    'DAY17_SYNTHETIC_MAP_002',
    'DAY17_SYNTHETIC_MAP_003',
    'DAY17_SYNTHETIC_MAP_004',
    'DAY17_SYNTHETIC_MAP_005'
)

ORDER BY t.tree_tag;
