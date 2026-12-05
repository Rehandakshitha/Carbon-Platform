# Carbon Platform - Scientific Limitations
## Data Quality, Model Assumptions, and Future Requirements

Date: 02 December 2026

Project Status:
Local research and demonstration prototype

---

# 1. Purpose

This document identifies the main scientific,
data-quality, and operational limitations of
the current Carbon Platform implementation.

The goal is to distinguish demonstrated
software functionality from scientifically
verified environmental performance.

---

# 2. Data Provenance

## 2.1 Environmental Data

The project processed historical environmental
information from public APIs and downloaded
datasets.

This includes climate and geographic information.

Although these sources provide real-world
environmental data, individual outputs may
require additional quality assurance.

Some data remain in local processed files
rather than the main PostgreSQL database.

## 2.2 District Boundaries

The database contains 25 district geometries.

Their geometry validity was checked.

However:

- Source authority is not independently verified.
- Official boundary accuracy is not certified.
- Geographic coverage against an authoritative
  national boundary remains to be validated.

Geometric validity does not prove that
boundaries are administratively authoritative.

## 2.3 Synthetic Data

The current PostgreSQL database includes:

One demonstration farm
One demonstration plot
Five synthetic trees
Six synthetic GHG observations

These records were created for testing.

They are not evidence of real tree planting
or field-based GHG monitoring.

---

# 3. Missing Tree Measurements

The current tree measurement table contains
zero records.

Consequently, the platform does not yet have
a field-observed dataset covering:

- Measured tree height
- Trunk diameter
- Measured or estimated tree age
- Repeat measurements over time
- Field-based growth observations

The listed fields describe important
measurement requirements, not necessarily
all fields in the current database schema.

Real observations will be needed to validate
model behaviour against actual tree growth.

---

# 4. Carbon Model Limitations

## 4.1 Demonstration Parameters

The Scenario Planner currently uses
demonstration assumptions and parameters.

The model has not been established as
fully calibrated against the relevant
Sri Lankan tree-growth field datasets.

## 4.2 District-Specific Calculations

Different districts can produce
different hypothetical results.

This shows that district-dependent inputs
affect the model outputs.

It does not establish that those
predictions are scientifically accurate.

## 4.3 Carbon Stock vs Net Removal

An increase in living-biomass carbon stock
is not automatically equal to a verified
net atmospheric carbon removal.

A verified carbon accounting assessment
would need to address matters such as:

- Baselines
- Additionality
- Permanence
- Leakage
- Mortality
- Harvest and biomass loss
- Relevant emissions
- Measurement uncertainty

These factors are not fully established
by the current demonstration outputs.

## 4.4 No Certified Carbon Credits

The application cannot issue or verify
carbon credits from the current results.

Scientific and methodological verification
would be required before any such claim.

---

# 5. GHG Observation Limitations

Six GHG observation records are stored.

All six records are synthetic.

They are not real measurements from
deployed monitoring equipment.

Future integration should include:

- Identified measurement instruments
- Measurement timestamps
- Units and calibration information
- Sensor data quality checks
- Source and provenance metadata
- Duplicate and missing-value handling

The current records demonstrate software
integration, not environmental monitoring.

---

# 6. Model Result Storage

Current database status:

Model runs: 0
Stored CO2 results: 0

The Scenario Planner can return
hypothetical projections to the webpage.

However, the demonstrated calculation
does not persist completed model runs
or carbon-stock results.

Future work should support:

- Saving model runs
- Recording model versions
- Saving input parameters
- Recording dataset versions
- Storing uncertainty estimates
- Maintaining calculation audit trails

---

# 7. Testing Limitations

The project completed automated tests
and local browser verification.

This establishes that the tested
functions behaved as expected.

It does not independently establish:

- Scientific predictive accuracy
- Production scalability
- Long-term operational reliability
- Security against real-world threats
- Accuracy of external data sources

The completed performance test used
an in-process FastAPI test client.

It was not a production concurrency
or network-load assessment.

---

# 8. Authentication and Security

The platform uses development
authentication tokens.

These are suitable only for the
current local demonstration setup.

Production deployment would require:

- Secure identity management
- Appropriate role-based permissions
- Protected secrets management
- HTTPS
- Authentication auditing
- Monitoring and error logging
- Security testing
- Operational backup procedures

Real passwords and tokens must not be
included in project documentation.

---

# 9. Recommended Scientific Improvements

Priority 1:
Collect real tree field measurements.

Priority 2:
Verify environmental data provenance.

Priority 3:
Calibrate growth models against
appropriate field observations.

Priority 4:
Quantify model uncertainty and error.

Priority 5:
Integrate real sensor or validated
third-party GHG observations.

Priority 6:
Persist and audit scientific
model runs and outputs.

Priority 7:
Obtain independent methodological
review before reporting verified
carbon removals.

---

# 10. Interpretation Guidance

The project can accurately be described as:

"A working local Carbon Platform prototype
that integrates geospatial data, database
services, web interfaces, and hypothetical
tree carbon-stock modelling."

The project should not be described as:

"A scientifically verified carbon-removal
platform using real tree and GHG measurements."

The second description is not supported
by the current data and validation status.

---

# 11. Final Statement

The Carbon Platform demonstrates that
the implemented software workflow works
in the tested local environment.

Scientific reliability and operational
readiness require additional development,
real-world measurements, calibration,
verification, and security improvements.

End of Scientific Limitations Document
