# CARBON PLATFORM
## Day 20 - Final Handover and Development Checkpoint

Date: 02 December 2026
Project: Carbon Platform
Development workflow: 20 days
Status: Local development prototype verified

---

# 1. Project Summary

The Carbon Platform is a Python-based
environmental and geospatial data application.

The platform integrates:

- PostgreSQL and PostGIS
- Python environmental data processing
- FastAPI backend services
- Tree registry functionality
- Geographic tree visualization
- District-level statistics
- Greenhouse gas observation displays
- Hypothetical tree carbon-stock modelling

The project is a working local research prototype.

It is not a production-ready or independently
scientifically verified carbon-credit system.

---

# 2. Final System Components

Database:
PostgreSQL with PostGIS

Main database:
carbon_platform_dev

Main database schema:
carbon

Backend:
FastAPI

Web interface:
HTML, CSS, JavaScript

Development environment:
Python, Docker, VS Code, PowerShell

---

# 3. Final Database Status

Verified during Day 20:

Districts: 25
Farms: 1
Plots: 1
Trees: 5
Tree measurements: 0
Model runs: 0
Saved CO2 results: 0
GHG observations: 6

District geometries:

Present: 25
Missing: 0
Invalid: 0

The district boundaries remain provisionally sourced.

The farm, plot and five trees are demonstration data.

All six GHG observations are synthetic records.

---

# 4. Final Application Status

The following webpages were verified:

/trees
/tree-map
/district-dashboard
/scenario-planner

All four pages returned HTTP 200 during testing.

The user also confirmed that the main interfaces
were working in the browser.

---

# 5. API Verification

The following six operations were verified:

GET /api/trees?limit=50

GET /api/tree-map?limit=50

GET /api/district-summary

GET /api/ghg-observations?limit=50

GET /api/scenario-planner/options

POST /api/scenario-planner/run

All six operations returned HTTP 200.

The application also provides individual tree
detail and tree-result endpoints.

Refer to:

docs/day20_api_reference.md

---

# 6. Scenario Planner Status

The Scenario Planner supports demonstration
districts including:

- Colombo
- Kandy
- Anuradhapura

Demonstration species include:

- Mango
- Teak
- Jackfruit

The model produces hypothetical projections
for 1, 5, 10 and 20 years.

During the Day 20 browser demonstration:

100 hypothetical Jackfruit trees in Colombo
produced a higher 20-year estimate than
100 hypothetical Jackfruit trees in Anuradhapura.

The results are model projections based on
demonstration assumptions.

They are not verified carbon removals.

Scenario calculations do not store new trees
or completed carbon results in PostgreSQL.

---

# 7. Testing Summary

Day 17 automated tests:
23 passed

Day 18 automated tests:
28 passed

Day 19 automated tests:
26 passed

Total previously verified:
77 tests passed

Day 19 local performance testing:

60 measured requests completed successfully.

Day 20:

Database inspection passed.

API verification passed.

Browser demonstration confirmed working
Tree Registry, Tree Map, District Dashboard
and Scenario Planner.

These results describe the tested local setup.

---

# 8. Problems Resolved

District geometry issue:

Existing district records were missing
geometric boundaries.

All 25 geometries were restored using
the available provisional GeoJSON dataset.

Database authentication issue:

During Day 20, the database connection
initially failed because an incorrect password
was entered.

After correcting the password, the
Python database connection and FastAPI
verification succeeded.

No database password reset or database
recreation was needed.

---

# 9. Important Scientific Limitations

The platform currently lacks:

- Real tree field measurements
- Real GHG monitoring observations
- Completed persisted model results
- Field-calibrated tree-growth predictions
- Independent scientific verification
- Production-grade authentication
- Production deployment validation

The platform must not claim that its
demonstration results are verified
carbon removals or carbon credits.

---

# 10. Handover Documentation

Final project documents:

docs/day20_system_architecture.md

docs/day20_api_reference.md

docs/day20_final_project_report.md

docs/day20_scientific_limitations.md

docs/day20_checkpoint_handover.md

The documentation package includes
these five files only.

It does not include the application source
code, PostgreSQL database, Docker volumes,
development tokens or database passwords.

---

# 11. Local Application Startup

Prerequisites:

- Python environment configured
- Required dependencies installed
- Docker and PostgreSQL running
- Correct CARBON_DATABASE_URL configured
- Development authentication tokens configured

From the project root:

python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

Open the application using a local browser.

Never place actual database credentials
or authentication tokens in documentation
or a publicly shared repository.

---

# 12. Recommended Future Development

Priority 1:
Integrate actual tree measurements.

Priority 2:
Validate environmental data provenance.

Priority 3:
Calibrate and independently validate
the tree-growth and carbon models.

Priority 4:
Implement saved model runs and results.

Priority 5:
Integrate real GHG observations.

Priority 6:
Improve production authentication,
security, backup and deployment.

Priority 7:
Perform production-level testing and
independent scientific review.

---

# 13. Final Conclusion

The planned 20-day local development workflow
has produced a functioning Carbon Platform
research prototype.

The main database, API and web application
features were verified successfully.

The project demonstrates geospatial data
integration and hypothetical carbon-stock
modelling.

Further development is required before
the system can provide scientifically verified
or production-grade carbon accounting.

End of Day 20 Checkpoint
