# Day 6 — Carbon Platform Database Implementation Handover

**Status:** Initial schema creation, seed imports, and post-import validation completed successfully.  
**Database:** `carbon_platform_dev`  
**Schema:** `carbon`  
**Database engine:** PostgreSQL 16 with PostGIS 3.4  
**Deployment:** Existing `climate-postgres` Docker container; database isolated from `climate_warehouse`.

## 1. Completed work

- Prepared database design documentation (`docs/day6_database_design.md`) and the initial SQL migration (`sql/migrations/001_create_carbon_schema.sql`).
- Created and verified 13 tables: `districts`, `district_environment`, `species`, `species_traits`, `farms`, `plots`, `trees`, `measurements`, `sensors`, `readings`, `model_runs`, `results`, `provenance`.
- Inspected primary-key/foreign-key constraints; the query returned 31 constraint rows.
- Prepared source CSV data in Python and imported the following initial records:

| Table | Imported rows | Notes |
|---|---:|---|
| `carbon.districts` | 25 | Sri Lankan district reference records |
| `carbon.species` | 10 | Species/categories; 2 scientific identities pending confirmation |
| `carbon.district_environment` | 25 | One provisional environmental profile per district |
| `carbon.species_traits` | 18 | Provisional, unreviewed research candidates covering 8 species/categories |
| **Total** | **78** | Across these four tables |

## 2. Final verification (observed output)

The final read-only SQL query returned:

| Validation item | Result |
|---|---:|
| District records | 25 |
| Species/category records | 10 |
| Environmental profiles | 25 |
| Scientific trait records | 18 |
| Distinct districts with environmental profiles | 25 |
| Environmental profiles with `review_status = 'provisional'` | 25 |
| Traits with `review_status = 'candidate'` | 18 |
| Traits with `confidence = 'unreviewed'` | 18 |

**Result:** All eight count and status checks matched the expected values.

## 3. Data and scientific safeguards

- Environmental profiles retain distinct source-method/period descriptions for CHIRPS 2024 and NASA POWER 1991–2020, with source metadata and review flags.
- The 18 imported traits comprise six wood-density candidates, two palm stem-density candidates, six IPCC carbon-fraction candidates, and four growth-model equation candidates.
- No species-level root-to-shoot ratios or stomatal-density values were invented or imported from blank source fields.
- Growth equations remain candidates; they have not been calibrated for annual tree CO₂ calculations.
- Mahogany and Tea shade trees still require scientific identity confirmation. Both are kept as database records with pending confirmation, not assigned unverified species-specific parameters.
- These imports do **not** constitute scientific approval to run or publish district-level CO₂ absorption estimates.

## 4. Files used in local project

**Database design and migration**
- `docs/day6_database_design.md`
- `sql/migrations/001_create_carbon_schema.sql`

**Data preparation scripts**
- `python/prepare_database_seed_data.py`
- `python/prepare_district_environment_seed.py`
- `python/inspect_species_traits.py`
- `python/prepare_species_traits_seed.py`

**Seed imports**
- `sql/seeds/002_seed_carbon_reference_data.sql`
- `sql/seeds/003_seed_district_environment.sql`
- `sql/seeds/004_seed_species_traits.sql`

**Prepared CSV files**
- `data/processed/day6_districts_seed_v0.csv`
- `data/processed/day6_species_seed_v0.csv`
- `data/processed/day6_district_environment_seed_v0.csv`
- `data/processed/day6_species_traits_seed_v0.csv`

## 5. Outstanding review and next steps

1. Obtain mentor approval for provisional district environmental profiles, any spatial-data quality issues, species identities, and applicability of literature-derived scientific parameters.
2. Confirm approved biomass equations, model coefficients, root-to-shoot assumptions, and measurement requirements before calculating CO₂ absorption.
3. Preserve source references and version identifiers for every downstream model run; do not treat provisional candidates as validated defaults.
4. Before future data loading, use migrations/seed scripts with explicit duplicate handling and transactions; never re-run one-time seed imports against populated tables without reviewing the impact.
5. Continue next-phase farm, plot, tree, measurement, model-run, and results integration only after agreeing the required inputs and model scope.

## 6. Reusable read-only validation command

Run from PowerShell:

```powershell
docker exec climate-postgres psql -U climate -d carbon_platform_dev -c "SELECT (SELECT COUNT(*) FROM carbon.districts) AS districts, (SELECT COUNT(*) FROM carbon.species) AS species, (SELECT COUNT(*) FROM carbon.district_environment) AS environmental_profiles, (SELECT COUNT(*) FROM carbon.species_traits) AS scientific_traits, (SELECT COUNT(DISTINCT district_id) FROM carbon.district_environment) AS districts_covered, (SELECT COUNT(*) FROM carbon.district_environment WHERE review_status = 'provisional') AS provisional_profiles, (SELECT COUNT(*) FROM carbon.species_traits WHERE review_status = 'candidate') AS candidate_traits, (SELECT COUNT(*) FROM carbon.species_traits WHERE confidence = 'unreviewed') AS unreviewed_traits;"
```

**Boundary of completion:** Day 6 database structure and initial validated seed loading are complete. Scientific calibration, approvals, and production readiness remain pending.
