# CARBON PLATFORM
## Final Internship Project Report

Date: 02 December 2026
Project Type: Geospatial and Environmental Data Platform
Development Stage: Local Research Prototype
Status: Final Development Verification Completed

---

# 1. Executive Summary

The Carbon Platform is a geospatial and environmental
data application designed to support the organization,
visualization, and analysis of tree-related and
environmental information in Sri Lanka.

The system combines:

- Python data processing
- PostgreSQL database management
- PostGIS spatial data operations
- FastAPI backend services
- Interactive web interfaces
- Tree growth and carbon-stock modelling

The platform provides a Tree Registry, Tree Map,
District Dashboard, and Scenario Planner.

The final development stage verified that the
application, database connections, main API
operations, and demonstration calculations work
in the tested local environment.

The platform currently uses provisional public
environmental information and synthetic
demonstration records.

The results are not independently verified
carbon-removal estimates or carbon credits.

---

# 2. Project Objectives

The project was developed to:

1. Organize geographical and environmental data
   for Sri Lankan districts.

2. Create a structured PostgreSQL database
   supporting farms, plots, trees, and measurements.

3. Develop a geospatial tree registry and map.

4. Support environmental and district-level analysis.

5. Integrate Python-based tree growth and
   carbon-stock estimation models.

6. Build accessible web interfaces using FastAPI.

7. Test functionality, data integrity, API behavior,
   security controls, and application reliability.

---

# 3. Technologies Used

Programming Language:
Python

Database:
PostgreSQL

Spatial Database Extension:
PostGIS

Backend Framework:
FastAPI

Web Interface:
HTML, CSS, and JavaScript

Development Tools:
Visual Studio Code
PowerShell
Docker

Data Formats:
CSV
GeoJSON
JSON
Raster datasets

Supporting Python Libraries:
Database, geospatial, data-processing,
scientific-computing, and API libraries
used throughout development.

---

# 4. Environmental Data Collection

The project processed geographical and
environmental information from external sources.

Environmental variables included:

- Temperature
- Rainfall
- Solar radiation
- Elevation
- Soil descriptions
- Agroecological zone information
- District boundaries

Examples of data sources and approaches:

- NASA POWER climate API
- Downloaded rainfall datasets
- Elevation datasets
- GIS district boundary files
- Existing environmental data tables

Python scripts performed collection, cleaning,
validation, transformations, and aggregation.

Some processed datasets remain in local files.

Not every dataset has been loaded into the
application's PostgreSQL database.

---

# 5. Database Development

Database Name:
carbon_platform_dev

Main Schema:
carbon

Important tables include:

carbon.districts
carbon.farms
carbon.plots
carbon.trees
carbon.measurements
carbon.model_runs
carbon.results
carbon.third_party_ghg_measurements

PostGIS was used for storing and checking
geographical information.

## 5.1 Verified Database Records

Day 20 verification results:

Districts: 25
Farms: 1
Plots: 1
Trees: 5
Tree Measurements: 0
Model Runs: 0
Stored CO2 Results: 0
GHG Observations: 6

## 5.2 District Geometries

All 25 district records had geometries.

Missing geometries: 0

Invalid geometries: 0

A previous Day 19 validation also confirmed
no positive-area overlap between district polygons.

The boundaries are provisionally sourced and
have not been independently certified against
an authoritative administrative boundary source.

## 5.3 Demonstration Records

The database currently contains:

- One demonstration farm
- One demonstration plot
- Five synthetic tree records
- Six synthetic GHG observations

These records support application testing.

They should not be presented as real field
measurements or real monitoring observations.

---

# 6. Carbon Modelling

The project developed Python-based components
for exploring tree growth and changes in
carbon stored in living biomass.

Development included work on:

- Biomass estimation concepts
- Growth calculations
- Site-adjusted tree growth
- Environmental modifiers
- Productivity-related modelling
- Carbon-stock calculations
- Uncertainty exploration

The Scenario Planner demonstrates how
different selected environmental conditions
can influence hypothetical projections.

## 6.1 Scenario Planner

Available demonstration districts:

- Colombo
- Kandy
- Anuradhapura

Available demonstration species:

- Mango
- Teak
- Jackfruit

Users can enter a hypothetical number of trees.

The model returns projection periods of:

- 1 year
- 5 years
- 10 years
- 20 years

## 6.2 Observed Demonstration Behavior

During Day 20 browser verification, the
same hypothetical number and species of
trees produced different model outputs
for Colombo and Anuradhapura.

For the tested 100-tree Jackfruit scenario,
Colombo produced a higher 20-year estimate.

This demonstrates sensitivity to the
district-dependent model inputs.

It does not establish scientific accuracy.

## 6.3 Scientific Interpretation

Scenario outputs represent hypothetical
changes in living-biomass carbon stock.

They are not:

- Verified net greenhouse gas removals
- Independently measured sequestration
- Certified carbon credits
- Guaranteed future outcomes

The present implementation requires field-based
calibration and scientific validation.

---

# 7. Backend API Development

The application exposes eight main API routes.

GET /api/trees

GET /api/trees/{tree_id}

GET /api/tree-map

GET /api/tree-results/{tree_id}

GET /api/district-summary

GET /api/ghg-observations

GET /api/scenario-planner/options

POST /api/scenario-planner/run

The APIs connect user interfaces to stored
records and Python calculation functions.

The application uses development authentication
tokens for protected endpoints.

Detailed endpoint descriptions are available in:

docs/day20_api_reference.md

---

# 8. Frontend Development

Four main webpages were verified:

## 8.1 Tree Registry

Displays registered tree records and
their available attributes.

## 8.2 Tree Map

Displays registered tree locations
using geographical information.

## 8.3 District Dashboard

Provides district-level statistics
and access to GHG observations.

## 8.4 Scenario Planner

Accepts demonstration input selections
and displays hypothetical projections
from the Python model.

All four webpages were accessible and
manually confirmed working during Day 20.

---

# 9. System Validation and Testing

## 9.1 Day 19 Automated Testing

Previously completed automated tests:

Day 17: 23 passed

Day 18: 28 passed

Day 19: 26 passed

Total: 77 passed

Tests covered implemented features,
scenario scientific flags, API security,
error handling, and reliability behavior.

## 9.2 Day 19 Performance Testing

A local in-process FastAPI test was performed.

Six API operations were measured.

All 60 measured requests returned HTTP 200.

These measurements do not represent
production-load or network performance tests.

## 9.3 Day 20 Database Verification

The database verification passed.

All expected record counts were confirmed.

All 25 district geometries were present.

All six GHG records were labelled synthetic.

## 9.4 Day 20 API Verification

The following operations passed:

Tree Registry API

Tree Map API

District Summary API

GHG Observations API

Scenario Options API

Scenario Calculation API

All six tested operations returned HTTP 200.

## 9.5 Day 20 Browser Verification

The following interfaces were confirmed working:

Tree Registry
Tree Map
District Dashboard
Scenario Planner

The Scenario Planner demonstrated different
outputs for different district selections.

---

# 10. Challenges Encountered

## 10.1 Geospatial Data Integration

Some district boundary geometries were
initially missing from PostgreSQL.

These were restored from the available
local GeoJSON source and validated.

## 10.2 District Name Standardization

District name differences such as
Monaragala and Moneragala required
consistent mapping during processing.

## 10.3 Database Authentication

During Day 20, the initial FastAPI
connection failed because the supplied
database credentials were incorrect.

Correcting the credentials restored access.

The database records were not recreated
or reinserted to resolve this issue.

## 10.4 Scientific Data Availability

The application does not yet contain
real tree measurements or real GHG
monitoring observations.

Synthetic records were used for testing.

---

# 11. Key Achievements

The completed development work includes:

1. A functioning local PostgreSQL/PostGIS database.

2. Integration of 25 provisional district geometries.

3. A working tree registry and geographic map.

4. A district dashboard with GHG test-data access.

5. A Python-based hypothetical Scenario Planner.

6. Working FastAPI services.

7. Development authentication and API validation.

8. Automated testing across major modules.

9. Verified application behavior in the browser.

10. Technical architecture and API documentation.

These achievements demonstrate a functioning
research and demonstration platform.

---

# 12. Limitations

The current platform has important limitations.

- No real tree measurement dataset is stored.
- No actual sensor-based GHG dataset is integrated.
- No completed carbon-model results are persisted.
- Tree and GHG demonstration records are synthetic.
- Scientific model parameters require calibration.
- Boundary data provenance requires verification.
- Field-based model validation is incomplete.
- Production security has not been implemented.
- Production deployment and load testing are pending.

Detailed limitations are documented separately in:

docs/day20_scientific_limitations.md

---

# 13. Recommended Future Work

Future development should focus on:

1. Collecting real tree measurement datasets.

2. Creating validated measurement ingestion workflows.

3. Integrating actual GHG observations.

4. Verifying public-data source provenance.

5. Calibrating growth models against field data.

6. Quantifying uncertainty and prediction error.

7. Saving and versioning completed model runs.

8. Improving authentication and access controls.

9. Implementing automated deployment procedures.

10. Conducting independent scientific review.

---

# 14. Conclusion

The Carbon Platform has reached the final
verification stage of its planned 20-day
local development workflow.

The application successfully demonstrates
environmental data organization, geospatial
database integration, tree registry functions,
district-level visualization, and hypothetical
carbon-stock projections.

Its database, main APIs, and web interfaces
were verified during Day 20.

The platform is suitable for demonstrating
the implemented research prototype.

Real measurements, scientific calibration,
independent verification, and production
hardening are still required before it can
support reliable operational carbon estimates.

---

End of Final Project Report
