# Day 6 — Carbon Platform Database Design (Draft)

**Scope:** PostgreSQL + PostGIS data architecture. **Status:** Proposed; not yet deployed or mentor-approved.

## Goal

Connect our Day 4 district dataset and Day 5 species library to real tree/plot records, field measurements, sensor observations, and versioned model results. This is the Day 6 ERD and initial database migration deliverable. It is not the CO₂ calculation implementation.

## Entity relationship diagram

```mermaid
erDiagram
    DISTRICTS ||--o{ FARMS : contains
    DISTRICTS ||--o{ DISTRICT_ENVIRONMENT : has_version
    FARMS ||--o{ PLOTS : contains
    PLOTS ||--o{ TREES : contains
    SPECIES ||--o{ TREES : classifies
    SPECIES ||--o{ SPECIES_TRAITS : has_evidence
    TREES ||--o{ MEASUREMENTS : measured_over_time
    PLOTS ||--o{ SENSORS : hosts
    SENSORS ||--o{ READINGS : produces
    MODEL_RUNS ||--o{ RESULTS : produces
    TREES ||--o{ RESULTS : may_target
    PLOTS ||--o{ RESULTS : may_target
    DISTRICTS ||--o{ RESULTS : may_target
    PROVENANCE ||--o{ SPECIES_TRAITS : cites
    PROVENANCE ||--o{ MEASUREMENTS : documents
    PROVENANCE ||--o{ READINGS : documents
    PROVENANCE ||--o{ DISTRICTS : boundary_source
```

## Table dictionary (13 tables)

| Table | What it stores | Examples of key fields |
|---|---|---|
| `districts` | 25 Sri Lankan districts, boundary geometries | district_id, district_name, geom |
| `district_environment` | Versioned Day 4 district environmental profiles | district_id, profile_version, CHIRPS 2024, NASA 1991–2020, source references |
| `species` | The 10 priority species / categories; identity may be unresolved | species_id, common_name, scientific_name, identity_status |
| `species_traits` | Individual candidate or approved traits, with provenance per value | species_id, trait_name, numeric_value, unit, provenance_id, review_status |
| `provenance` | Sources, source versions, units, access dates, confidence | provenance_id, source_url, source_version |
| `farms` | Farmer/organization land units | farm_id, district_id, location |
| `plots` | Boundaries/areas inside a farm | plot_id, farm_id, boundary |
| `trees` | Individual trees belonging to plots | tree_id, plot_id, species_id, location |
| `measurements` | Repeated DBH/height measurements | measurement_id, tree_id, measured_at, dbh_cm, height_m |
| `sensors` | Sensor devices and calibration metadata | sensor_id, plot_id, tree_id, sensor_type |
| `readings` | Timestamped sensor values and quality flags | sensor_id, observed_at, value, unit |
| `model_runs` | The version/tier/configuration of each model run | model_run_id, model_version, tier, parameters |
| `results` | Modelled annual NET CO₂e removal and 90% interval | run_id, one target, median, p05, p95, quality_score |

## Data Analyst concepts

- **Primary key (PK):** unique ID for a record. Example: `district_id`.
- **Foreign key (FK):** a reference to another table. Example: every `farm` points to a valid `district`.
- **One-to-many:** one farm has many plots; one plot has many trees.
- **Normalization:** avoid repeating the full species name and scientific details inside every tree record.
- **Data provenance:** keep source/version/units for scientific values and observations.
- **Time series:** a tree can have many measurements at different dates; a sensor can have many timestamped readings.
- **Spatial data:** `geometry(..., 4326)` stores map coordinates and boundaries; GiST indexes accelerate geographic queries.

## Critical design choices

1. **Separate database:** use a dedicated `carbon_platform_dev` database; never run this migration in the earlier `climate_warehouse` database.
2. **Provisional data:** unresolved species names remain blank, not guessed. Trait evidence is kept separate from approved parameters.
3. **Data sources differ:** CHIRPS 2024 is a district-raster summary; NASA 1991–2020 climate is point-based; keep their provenance and field names distinct.
4. **Modelled, not verified:** annual net removal output is an estimate, with p05/p95 uncertainty. This schema does not issue carbon credits.
5. **History preserved:** repeated DBH/height observations have dates; model runs store the model version and input snapshot.
6. **Pending design extensions:** role/permissions, ingestion approval/audit trail, sensor observation channels, third-party GHG read-only feed, management losses and harvested-wood lifetime tables will be specified in subsequent tasks. This draft is not the full production schema.
7. **DB checks cannot enforce everything:** the application/import scripts must verify that tree points lie in their plots, sensor tree/plot IDs agree, and district/plot spatial assignments are consistent.

## Files

- SQL migration: `sql/migrations/001_create_carbon_schema.sql`
- ERD and data dictionary: `docs/day6_database_design.md`

## Implementation order

1. Inspect local Postgres/PostGIS availability without modifying existing projects.
2. Create a NEW development database named `carbon_platform_dev`.
3. Run the SQL migration exactly once in that database; check its 13 tables.
4. Create seed/import scripts for the 25 districts and 10 species while preserving unknowns and source fields.
5. Add validation tests, then prepare Day 6 mentor-review notes.

**Checkpoint:** ERD and migration drafted; database installation/execution and import have not yet been verified.
