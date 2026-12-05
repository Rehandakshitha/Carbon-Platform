# Carbon Platform - System Architecture

Date: 2026-12-02
Project status: Local research and demonstration prototype

## 1. Project Overview

The Carbon Platform is a geospatial and environmental
data application developed using Python, FastAPI,
PostgreSQL, PostGIS, and web technologies.

Its main functions include:

- Maintaining a tree registry
- Displaying tree locations on a map
- Providing district-level statistics
- Displaying greenhouse gas observations
- Running hypothetical carbon-stock scenarios

The platform is a working prototype, not a
scientifically verified carbon-credit system.

## 2. High-Level Architecture

PUBLIC ENVIRONMENTAL DATA
    |
    |-- Public APIs (including NASA POWER)
    |-- GIS boundary datasets
    |-- Rainfall and elevation datasets
    |-- CSV, GeoJSON, and raster files
    |
    v
PYTHON DATA PROCESSING
    |
    |-- Data cleaning
    |-- Data validation
    |-- Geospatial processing
    |-- Environmental summaries
    |
    v
DATA STORAGE
    |
    |-- PostgreSQL + PostGIS
    |-- Local CSV and GeoJSON datasets
    |-- Other processed data files
    |
    v
FASTAPI BACKEND
    |
    |-- Database access
    |-- Development authentication
    |-- Data retrieval endpoints
    |-- Python carbon modelling
    |
    v
WEB APPLICATION
    |
    |-- Tree Registry
    |-- Tree Map
    |-- District Dashboard
    |-- Scenario Planner

Not all processed environmental datasets are stored
in PostgreSQL.

## 3. Data Collection and Processing

The project has processed historical environmental
data from external datasets and public APIs.

Examples include:

- Temperature
- Rainfall
- Solar radiation
- Elevation
- District administrative boundaries

Python scripts prepare these datasets for analysis.

Some processed outputs are stored as local files.
Selected records are stored in PostgreSQL.

## 4. Database Architecture

Database: carbon_platform_dev

Main database schema: carbon

Important tables:

carbon.districts
carbon.farms
carbon.plots
carbon.trees
carbon.measurements
carbon.model_runs
carbon.results
carbon.third_party_ghg_measurements

PostGIS supports geographic data types and
spatial calculations.

## 5. Database Verification - Day 20

Verified record counts:

Districts: 25
Farms: 1
Plots: 1
Trees: 5
Tree measurements: 0
Model runs: 0
Stored CO2 results: 0
GHG observations: 6

All 25 district geometries were present and valid
in the checks performed.

The five trees are synthetic demonstration records
in Colombo.

The six GHG observations are synthetic test records.

The district boundaries are provisionally sourced
and are not independently certified as authoritative.

## 6. FastAPI Backend

The backend connects the web application to
the PostgreSQL database and Python calculations.

It provides endpoints for:

- Registered tree information
- Tree map coordinates
- Individual tree details
- Individual tree result retrieval
- District summary statistics
- GHG observations
- Scenario selection options
- Scenario calculations

Development authentication uses configured
environment-variable tokens.

This authentication is intended for local
development, not production security.

## 7. Python Carbon Modelling

The Scenario Planner uses the existing Python
site-adjusted tree-growth model.

Users select a demonstration district,
species, and hypothetical tree count.

The model produces projected changes in
living-biomass carbon stock for:

1 year
5 years
10 years
20 years

These are hypothetical model outputs.

They are not verified net carbon removals or
approved carbon credits.

The demonstrated scenario calculation does
not save new tree records or model results.

## 8. Web Application

Tree Registry:
Displays registered trees.

Tree Map:
Displays geographic tree locations.

District Dashboard:
Displays district-level statistics and
GHG observations.

Scenario Planner:
Runs hypothetical calculations and
displays their projections.

## 9. Data Provenance and Limitations

Real or provisionally sourced data:

- Historical environmental observations
- Processed district-level climate information
- Geographic boundary datasets

Synthetic demonstration data:

- One farm
- One plot
- Five registered trees
- Six GHG observations

Outstanding scientific requirements:

- Real tree field measurements
- Model calibration using field observations
- Uncertainty validation against measured data
- Independent scientific verification
- Verification of source-data provenance
- Production-grade security and deployment

The platform should not describe its
projections as verified carbon removal.

## 10. Verification Summary

Day 19:
77 automated tests passed across Days 17-19.

Day 20:
Database inspection passed.
Four application webpages returned HTTP 200.
Five data-retrieval APIs returned HTTP 200.
Scenario calculation verification passed.
Six synthetic GHG records were retrieved.

Browser checks confirmed that the Tree Registry,
Tree Map, District Dashboard, and Scenario Planner
are working.

All results reflect the tested local environment.

## 11. System Status

The Carbon Platform is a functioning local
prototype with working database integration,
geospatial features, dashboards and hypothetical
carbon-stock modelling.

Further real-data integration, scientific validation
and production hardening are required.
