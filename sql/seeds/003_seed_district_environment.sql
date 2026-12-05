-- Carbon Platform | Day 6 | Seed 003: district environmental profiles
-- Run ONLY against carbon_platform_dev via:
-- psql -X -v ON_ERROR_STOP=1 -1 -f /tmp/003_seed_district_environment.sql
-- Required CSV: /tmp/day6_district_environment_seed_v0.csv
-- Transaction provided by psql -1; do NOT add BEGIN/COMMIT here.

-- Prevent accidentally running against the existing climate project.
DO $$
BEGIN
  IF current_database() <> 'carbon_platform_dev' THEN
    RAISE EXCEPTION 'Wrong database: %, expected carbon_platform_dev', current_database();
  END IF;
  IF (SELECT count(*) FROM carbon.districts) <> 25 THEN
    RAISE EXCEPTION 'Expected 25 reference districts before import.';
  END IF;
  IF EXISTS (SELECT 1 FROM carbon.district_environment) THEN
    RAISE EXCEPTION 'Environmental profiles already exist. Initial import cancelled.';
  END IF;
END
$$;

-- Stage the transformed CSV exactly as it was exported from Python.
-- TEXT columns allow checking completeness and district-name matches before insertion.
CREATE TEMP TABLE _district_environment_seed_stage (
  district_name TEXT,
  profile_version TEXT,
  agrozone_coverage_pct TEXT,
  rainfall_2024_chirps_mm TEXT,
  climate_1991_2020_nasa_point_temp_c TEXT,
  climate_1991_2020_nasa_point_solar_kwh_m2_day TEXT,
  climate_1991_2020_nasa_point_rain_mm TEXT,
  monthly_rainfall_2024_json TEXT,
  monthly_nasa_rainfall_1991_2020_json TEXT,
  source_references TEXT,
  other_environment_attributes TEXT,
  review_status TEXT
) ON COMMIT DROP;

-- The explicit column list matches the field order in the Day 6 Python seed output.
\copy _district_environment_seed_stage (district_name, profile_version, agrozone_coverage_pct, rainfall_2024_chirps_mm, climate_1991_2020_nasa_point_temp_c, climate_1991_2020_nasa_point_solar_kwh_m2_day, climate_1991_2020_nasa_point_rain_mm, monthly_rainfall_2024_json, monthly_nasa_rainfall_1991_2020_json, source_references, other_environment_attributes, review_status) FROM '/tmp/day6_district_environment_seed_v0.csv' WITH (FORMAT csv, HEADER true, NULL '')

-- Validate the complete staging set before touching permanent tables.
DO $$
BEGIN
  IF (SELECT count(*) FROM _district_environment_seed_stage) <> 25 THEN
    RAISE EXCEPTION 'Expected 25 environmental CSV records.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _district_environment_seed_stage
    GROUP BY district_name HAVING count(*) <> 1
  ) THEN
    RAISE EXCEPTION 'Duplicate district names in environmental CSV.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _district_environment_seed_stage s
    LEFT JOIN carbon.districts d ON d.district_name = s.district_name
    WHERE d.district_id IS NULL
  ) THEN
    RAISE EXCEPTION 'Environmental CSV includes an unknown district name.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM carbon.districts d
    LEFT JOIN _district_environment_seed_stage s ON s.district_name = d.district_name
    WHERE s.district_name IS NULL
  ) THEN
    RAISE EXCEPTION 'Environmental CSV is missing a reference district.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM _district_environment_seed_stage s
    WHERE coalesce(btrim(s.profile_version),'') <> 'day4_v7_1991_2020_provisional'
       OR coalesce(btrim(s.review_status),'') <> 'provisional'
       OR s.agrozone_coverage_pct IS NULL
       OR s.rainfall_2024_chirps_mm IS NULL
       OR s.climate_1991_2020_nasa_point_temp_c IS NULL
       OR s.climate_1991_2020_nasa_point_solar_kwh_m2_day IS NULL
       OR s.climate_1991_2020_nasa_point_rain_mm IS NULL
       OR s.monthly_rainfall_2024_json IS NULL
       OR s.monthly_nasa_rainfall_1991_2020_json IS NULL
       OR s.source_references IS NULL
       OR s.other_environment_attributes IS NULL
  ) THEN
    RAISE EXCEPTION 'Provisional status, version, or required fields missing.';
  END IF;
END
$$;

-- JSON and numeric conversions are checked by PostgreSQL here.
-- If a conversion fails, -1 rolls back the entire import.
INSERT INTO carbon.district_environment (
  district_id,
  profile_version,
  agrozone_coverage_pct,
  rainfall_2024_chirps_mm,
  climate_1991_2020_nasa_point_temp_c,
  climate_1991_2020_nasa_point_solar_kwh_m2_day,
  climate_1991_2020_nasa_point_rain_mm,
  monthly_rainfall_2024_json,
  monthly_nasa_rainfall_1991_2020_json,
  other_environment_attributes,
  source_references,
  review_status
)
SELECT
  d.district_id,
  s.profile_version,
  s.agrozone_coverage_pct::numeric,
  s.rainfall_2024_chirps_mm::numeric,
  s.climate_1991_2020_nasa_point_temp_c::numeric,
  s.climate_1991_2020_nasa_point_solar_kwh_m2_day::numeric,
  s.climate_1991_2020_nasa_point_rain_mm::numeric,
  s.monthly_rainfall_2024_json::jsonb,
  s.monthly_nasa_rainfall_1991_2020_json::jsonb,
  s.other_environment_attributes::jsonb,
  s.source_references::jsonb,
  s.review_status
FROM _district_environment_seed_stage s
JOIN carbon.districts d ON d.district_name = s.district_name;

DO $$
BEGIN
  IF (SELECT count(*) FROM carbon.district_environment) <> 25 THEN
    RAISE EXCEPTION 'Import count mismatch: expected 25 rows.';
  END IF;
  IF EXISTS (
    SELECT 1 FROM carbon.district_environment e
    WHERE jsonb_typeof(e.monthly_rainfall_2024_json) NOT IN ('object','array')
       OR jsonb_typeof(e.monthly_nasa_rainfall_1991_2020_json) NOT IN ('object','array')
       OR jsonb_typeof(e.source_references) <> 'object'
       OR jsonb_typeof(e.other_environment_attributes) <> 'object'
  ) THEN
    RAISE EXCEPTION 'Incorrect JSON type in imported environmental profile.';
  END IF;
END
$$;

SELECT count(*) AS imported_environmental_profiles,
       count(DISTINCT district_id) AS districts_covered,
       count(*) FILTER (WHERE review_status = 'provisional') AS provisional_profiles
FROM carbon.district_environment;

SELECT d.district_name, e.rainfall_2024_chirps_mm AS chirps_2024_mm,
       e.climate_1991_2020_nasa_point_temp_c AS nasa_1991_2020_temp_c
FROM carbon.district_environment e
JOIN carbon.districts d USING (district_id)
ORDER BY d.district_name
LIMIT 8;
