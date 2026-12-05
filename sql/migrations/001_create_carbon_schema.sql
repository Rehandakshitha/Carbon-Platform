-- Carbon Platform | Day 6 | Migration 001
-- PostgreSQL 16+ / PostGIS 3.x proposed initial schema.
-- REVIEW STATUS: DRAFT. Run in a new carbon_platform_dev database, NOT climate_warehouse.
-- No existing tables are dropped, and no data is inserted.

BEGIN;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS carbon;

-- Provenance: source, version, units, confidence for imported measurements/traits.
CREATE TABLE carbon.provenance (
    provenance_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_name TEXT NOT NULL,
    source_url TEXT,
    source_version TEXT,
    source_unit TEXT,
    accessed_at TIMESTAMPTZ,
    confidence TEXT NOT NULL DEFAULT 'unreviewed'
        CHECK (confidence IN ('high', 'medium', 'low', 'unreviewed')),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Spatial administrative reference data, from Day 4.
CREATE TABLE carbon.districts (
    district_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    district_name TEXT NOT NULL UNIQUE,
    province TEXT,
    geom geometry(MultiPolygon, 4326),
    boundary_source_id BIGINT REFERENCES carbon.provenance(provenance_id),
    boundary_review_status TEXT NOT NULL DEFAULT 'provisional',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_districts_geom ON carbon.districts USING GIST (geom);

-- Versioned district environmental profile: preserve different data methods.
CREATE TABLE carbon.district_environment (
    profile_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    district_id INTEGER NOT NULL REFERENCES carbon.districts(district_id),
    profile_version TEXT NOT NULL,
    agrozone_coverage_pct NUMERIC(6,3)
        CHECK (agrozone_coverage_pct BETWEEN 0 AND 100),
    rainfall_2024_chirps_mm NUMERIC(12,3)
        CHECK (rainfall_2024_chirps_mm >= 0),
    climate_1991_2020_nasa_point_temp_c NUMERIC(9,3),
    climate_1991_2020_nasa_point_solar_kwh_m2_day NUMERIC(9,3)
        CHECK (climate_1991_2020_nasa_point_solar_kwh_m2_day >= 0),
    climate_1991_2020_nasa_point_rain_mm NUMERIC(12,3)
        CHECK (climate_1991_2020_nasa_point_rain_mm >= 0),
    monthly_rainfall_2024_json JSONB,
    monthly_nasa_rainfall_1991_2020_json JSONB,
    other_environment_attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    source_references JSONB NOT NULL DEFAULT '[]'::jsonb,
    review_status TEXT NOT NULL DEFAULT 'provisional',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (district_id, profile_version)
);

-- Tree species (unresolved identities may have a NULL scientific name).
CREATE TABLE carbon.species (
    species_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    common_name TEXT NOT NULL UNIQUE,
    scientific_name TEXT,
    equation_class TEXT,
    identity_status TEXT NOT NULL DEFAULT 'pending_confirmation',
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Source-specific scientific trait evidence; one species may have several sources.
CREATE TABLE carbon.species_traits (
    species_trait_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    species_id BIGINT NOT NULL REFERENCES carbon.species(species_id),
    trait_name TEXT NOT NULL,
    numeric_value NUMERIC,
    text_value TEXT,
    unit TEXT,
    provenance_id BIGINT REFERENCES carbon.provenance(provenance_id),
    evidence_context JSONB NOT NULL DEFAULT '{}'::jsonb,
    confidence TEXT NOT NULL DEFAULT 'unreviewed'
        CHECK (confidence IN ('high', 'medium', 'low', 'unreviewed')),
    review_status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (review_status IN ('candidate','approved','rejected')),
    last_reviewed_at TIMESTAMPTZ,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (numeric_value IS NOT NULL OR text_value IS NOT NULL)
);
CREATE INDEX idx_species_traits_species ON carbon.species_traits (species_id, trait_name);

-- Real-world structure: district -> farm -> plot -> tree.
CREATE TABLE carbon.farms (
    farm_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    farm_code TEXT NOT NULL UNIQUE,
    farm_name TEXT,
    district_id INTEGER NOT NULL REFERENCES carbon.districts(district_id),
    location geometry(Point, 4326),
    area_ha NUMERIC(12,4) CHECK (area_ha >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_farms_district ON carbon.farms (district_id);
CREATE INDEX idx_farms_location ON carbon.farms USING GIST (location);

CREATE TABLE carbon.plots (
    plot_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    farm_id BIGINT NOT NULL REFERENCES carbon.farms(farm_id),
    plot_code TEXT NOT NULL,
    boundary geometry(MultiPolygon, 4326),
    area_ha NUMERIC(12,4) CHECK (area_ha >= 0),
    land_use TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (farm_id, plot_code)
);
CREATE INDEX idx_plots_farm ON carbon.plots (farm_id);
CREATE INDEX idx_plots_boundary ON carbon.plots USING GIST (boundary);

CREATE TABLE carbon.trees (
    tree_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    plot_id BIGINT NOT NULL REFERENCES carbon.plots(plot_id),
    species_id BIGINT NOT NULL REFERENCES carbon.species(species_id),
    tree_tag TEXT UNIQUE,
    planted_on DATE,
    approximate_age_years NUMERIC(7,2)
        CHECK (approximate_age_years >= 0),
    location geometry(Point, 4326),
    tree_status TEXT NOT NULL DEFAULT 'active'
        CHECK (tree_status IN ('active','dead','harvested','unknown')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_trees_plot ON carbon.trees (plot_id);
CREATE INDEX idx_trees_species ON carbon.trees (species_id);
CREATE INDEX idx_trees_location ON carbon.trees USING GIST (location);

-- Repeated field measurements; never overwrite historical observations.
CREATE TABLE carbon.measurements (
    measurement_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tree_id BIGINT NOT NULL REFERENCES carbon.trees(tree_id),
    measured_at TIMESTAMPTZ NOT NULL,
    dbh_cm NUMERIC(9,3) CHECK (dbh_cm > 0),
    height_m NUMERIC(9,3) CHECK (height_m > 0),
    provenance_id BIGINT REFERENCES carbon.provenance(provenance_id),
    collected_by TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (dbh_cm IS NOT NULL OR height_m IS NOT NULL)
);
CREATE INDEX idx_measurements_tree_time ON carbon.measurements (tree_id, measured_at DESC);

-- Sensor registry and time-stamped observations; hardware is optional.
CREATE TABLE carbon.sensors (
    sensor_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    device_code TEXT NOT NULL UNIQUE,
    plot_id BIGINT NOT NULL REFERENCES carbon.plots(plot_id),
    tree_id BIGINT REFERENCES carbon.trees(tree_id),
    sensor_type TEXT NOT NULL,
    expected_unit TEXT NOT NULL,
    calibrated_at TIMESTAMPTZ,
    sensor_status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_sensors_plot ON carbon.sensors (plot_id);

CREATE TABLE carbon.readings (
    reading_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sensor_id BIGINT NOT NULL REFERENCES carbon.sensors(sensor_id),
    observed_at TIMESTAMPTZ NOT NULL,
    value NUMERIC NOT NULL,
    unit TEXT NOT NULL,
    quality_flag TEXT NOT NULL DEFAULT 'unchecked',
    provenance_id BIGINT REFERENCES carbon.provenance(provenance_id),
    received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (sensor_id, observed_at)
);
CREATE INDEX idx_readings_sensor_time ON carbon.readings (sensor_id, observed_at DESC);

-- Every model execution records method version, tier, and assumed parameters.
CREATE TABLE carbon.model_runs (
    model_run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_version TEXT NOT NULL,
    tier SMALLINT NOT NULL CHECK (tier BETWEEN 1 AND 3),
    run_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (run_status IN ('pending','running','completed','failed')),
    parameters JSONB NOT NULL DEFAULT '{}'::jsonb,
    input_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb,
    executed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    notes TEXT
);

-- A result targets exactly one tree, plot or district.
-- Values are ANNUAL NET modelled CO2e removal, NOT verified credits.
CREATE TABLE carbon.results (
    result_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_run_id BIGINT NOT NULL REFERENCES carbon.model_runs(model_run_id),
    tree_id BIGINT REFERENCES carbon.trees(tree_id),
    plot_id BIGINT REFERENCES carbon.plots(plot_id),
    district_id INTEGER REFERENCES carbon.districts(district_id),
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    net_removal_median_kgco2e NUMERIC NOT NULL,
    net_removal_p05_kgco2e NUMERIC NOT NULL,
    net_removal_p95_kgco2e NUMERIC NOT NULL,
    quality_score SMALLINT CHECK (quality_score BETWEEN 0 AND 100),
    assumptions JSONB NOT NULL DEFAULT '{}'::jsonb,
    verification_status TEXT NOT NULL DEFAULT 'modelled_unverified',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (num_nonnulls(tree_id, plot_id, district_id) = 1),
    CHECK (period_end >= period_start),
    CHECK (net_removal_p05_kgco2e <= net_removal_median_kgco2e),
    CHECK (net_removal_median_kgco2e <= net_removal_p95_kgco2e)
);
CREATE INDEX idx_results_run ON carbon.results (model_run_id);
CREATE INDEX idx_results_tree ON carbon.results (tree_id) WHERE tree_id IS NOT NULL;
CREATE INDEX idx_results_plot ON carbon.results (plot_id) WHERE plot_id IS NOT NULL;
CREATE INDEX idx_results_district ON carbon.results (district_id) WHERE district_id IS NOT NULL;

COMMIT;
