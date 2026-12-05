# Carbon Platform - API Reference

Date: 2026-12-02

Base URL:
http://127.0.0.1:8000

Backend framework:
FastAPI

## 1. API Overview

The Carbon Platform exposes eight main API routes.

Five GET endpoints and one POST scenario endpoint
were included in the Day 20 application verification.

The other two routes were previously implemented
and tested during earlier development stages.

## 2. API Endpoints

### API 1 - Tree Registry

Method: GET
Route: /api/trees

Example:
GET /api/trees?limit=50

Purpose:
Retrieve registered tree information.

Data source:
PostgreSQL, carbon.trees and related records.

Current data:
Five synthetic demonstration trees.

### API 2 - Individual Tree Details

Method: GET
Route: /api/trees/{tree_id}

Purpose:
Retrieve details for a selected tree.

Data source:
PostgreSQL tree records.

### API 3 - Tree Map

Method: GET
Route: /api/tree-map

Example:
GET /api/tree-map?limit=50

Purpose:
Retrieve tree locations for map display.

Data source:
PostgreSQL/PostGIS geographic records.

Current data:
Five synthetic demonstration tree locations.

### API 4 - Individual Tree Results

Method: GET
Route: /api/tree-results/{tree_id}

Purpose:
Retrieve available stored carbon-model results
associated with an individual tree.

Current limitation:
No completed model results are currently saved.

### API 5 - District Summary

Method: GET
Route: /api/district-summary

Purpose:
Retrieve district-level statistics.

Data source:
PostgreSQL district, farm, plot and tree records.

Current data:
25 districts with provisional boundaries.

### API 6 - GHG Observations

Method: GET
Route: /api/ghg-observations

Example:
GET /api/ghg-observations?limit=50

Purpose:
Retrieve greenhouse gas observations.

Data source:
PostgreSQL third-party GHG measurements table.

Current data:
Six synthetic observations.

These values are not real sensor measurements.

### API 7 - Scenario Options

Method: GET
Route: /api/scenario-planner/options

Purpose:
Provide available demonstration inputs for
the Scenario Planner.

Demonstration districts:
Colombo, Kandy, Anuradhapura.

Demonstration species:
Mango, Teak, Jackfruit.

Data source:
Application-defined demonstration options.

The endpoint does not register new trees.

### API 8 - Scenario Calculation

Method: POST
Route: /api/scenario-planner/run

Purpose:
Calculate hypothetical carbon-stock projections.

Inputs include:
District
Species
Number of trees

Processing:
The FastAPI endpoint calls the existing
Python tree-growth model.

Outputs:
Hypothetical projections over
1, 5, 10 and 20 years.

Important limitations:
Results are unverified.
Results are not net carbon removals.
Results are not carbon credits.
Scenario execution does not save new
tree records or results to PostgreSQL.

## 3. Webpage Routes

/trees
/tree-map
/district-dashboard
/scenario-planner

These serve the application's webpages.

## 4. Authentication

Protected API operations use local
development bearer tokens.

Example request format:

Authorization: Bearer <DEVELOPMENT_TOKEN>

Tokens are configured using environment
variables on the FastAPI server.

Actual tokens, database passwords, and
full connection URLs must not be placed
in this document or committed to Git.

Development tokens are not a substitute
for production authentication.

## 5. API Data Workflow

For database-backed endpoints:

Webpage
   |
   v
HTTP request to FastAPI
   |
   v
Authentication and input validation
   |
   v
PostgreSQL query
   |
   v
JSON response
   |
   v
Webpage table or map

For scenario calculations:

Webpage selections
   |
   v
POST to Scenario Calculation API
   |
   v
Python growth model
   |
   v
Hypothetical calculation results
   |
   v
JSON response
   |
   v
Webpage projection chart

## 6. Day 20 Verification

Successfully tested:

GET /api/trees?limit=50

GET /api/tree-map?limit=50

GET /api/district-summary

GET /api/ghg-observations?limit=50

GET /api/scenario-planner/options

POST /api/scenario-planner/run

All six tested API operations returned HTTP 200.

This is a record of local functional testing,
not a production performance certification.

## 7. Known Limitations

Only five synthetic trees are registered.

No actual tree measurements are stored.

No completed carbon-model results are saved.

GHG observations are synthetic.

Scenario inputs and model parameters are
demonstration assumptions.

Scientific calibration and independent
validation remain future work.
