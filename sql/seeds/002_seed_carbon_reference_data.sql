-- Carbon Platform | Day 6 | Seed 002
-- Imports 25 districts and 10 species/categories from validated Day 4/5 seed CSVs.
-- Run only in carbon_platform_dev, using psql -1 -v ON_ERROR_STOP=1.
-- Both CSV files must first be copied into climate-postgres:/tmp/.
-- Do not add BEGIN/COMMIT: psql -1 wraps the entire script in one transaction.

-- Safety: do not mix seed data with any existing district/species records.
DO $$
BEGIN
    IF current_database() <> 'carbon_platform_dev' THEN
        RAISE EXCEPTION 'Wrong database: %, expected carbon_platform_dev', current_database();
    END IF;
    IF EXISTS (SELECT 1 FROM carbon.districts)
       OR EXISTS (SELECT 1 FROM carbon.species) THEN
        RAISE EXCEPTION 'Districts or species already contain data; initial seed aborted.';
    END IF;
END
$$;

-- psql's \copy reads CSV files available to the psql client inside Docker.
-- Blank scientific names are stored as SQL NULL, not a guessed species.
\copy carbon.districts (district_name, province, boundary_review_status) FROM '/tmp/day6_districts_seed_v0.csv' WITH (FORMAT csv, HEADER true, NULL '')
\copy carbon.species (common_name, scientific_name, equation_class, identity_status, notes) FROM '/tmp/day6_species_seed_v0.csv' WITH (FORMAT csv, HEADER true, NULL '')

-- Safety: fail and roll back if row counts are not as expected.
DO $$
BEGIN
    IF (SELECT COUNT(*) FROM carbon.districts) <> 25 THEN
        RAISE EXCEPTION 'Expected 25 districts; aborting.';
    END IF;
    IF (SELECT COUNT(*) FROM carbon.species) <> 10 THEN
        RAISE EXCEPTION 'Expected 10 species/categories; aborting.';
    END IF;
    IF (SELECT COUNT(*) FROM carbon.species WHERE scientific_name IS NULL) <> 2 THEN
        RAISE EXCEPTION 'Expected 2 unresolved scientific identities; aborting.';
    END IF;
END
$$;

SELECT 'districts' AS table_name, COUNT(*) AS row_count FROM carbon.districts
UNION ALL
SELECT 'species', COUNT(*) FROM carbon.species;

SELECT common_name, scientific_name, identity_status
FROM carbon.species
ORDER BY common_name;
