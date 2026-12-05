# Day 4 — District Master Data: Technical Summary

**Project:** Carbon Platform — District-Level Tree CO₂ Absorption Model  
**Task:** District Master Data Collection and Validation  
**Date:** 9 November 2026  
**Status:** Provisional Dataset — Ready for Mentor Review

## 1. Objective

Develop an initial environmental dataset covering Sri Lanka's 25 administrative districts to support the Carbon Platform's tree CO₂ absorption model.

The dataset includes agroecological classifications, rainfall, temperature, solar radiation, elevation, soil information and tree crop evidence.

## 2. Completed Work

### District Master and GIS Mapping
- Created the initial master dataset for all 25 districts.
- Downloaded district boundary and agroecological zone GeoJSON datasets from Sri Lanka NSDI.
- Identified 48 agroecological zone features.
- Calculated 182 geographic district-zone overlaps.
- Performed union-based spatial coverage validation.
- Identified 10 districts with less than 99% GIS coverage, including 3 below 95%.

### Rainfall
- Downloaded 12 monthly CHIRPS v3 raster files for 2024.
- Extracted estimated rainfall for all 25 districts.
- Generated 300 monthly rainfall records and 25 annual summaries.

### Temperature and Solar Radiation
- Connected to the NASA POWER API.
- Collected 2024 monthly temperature and solar radiation data.
- Calculated annual summaries using a single representative point per district.

### Historical Climate
- Retrieved NASA POWER records for 1991–2020.
- Processed 750 district-year records.
- Generated 300 long-term district-month summaries.
- Calculated long-term temperature, solar radiation and precipitation estimates.

### Elevation
- Used NASA SRTM elevation data through Open Topo Data.
- Collected 225 elevation samples across 25 districts.
- Calculated sampled elevation minimums, maximums and means.

### Soil Classification
- Extracted soil descriptions from the NSDI agroecological zone dataset.
- Linked soil descriptions to district-zone overlaps.
- Preserved raw descriptions and source information.

### Tree Crop Evidence
- Identified candidate crops from agroecological land-use attributes.
- Compared candidates with 2014 census cultivated-area figures for tea, rubber and coconut.
- Identified six differences between GIS mentions and historical census comparisons.
- Preserved historical figures separately from unverified current crop dominance.

## 3. Final Dataset

**File:** `data/districts/district_master_v7_climatology_provisional.csv`

- Districts: 25
- Columns: 74
- Reference period for historical climate: 1991–2020
- Dataset status: Provisional

## 4. Data Sources

| Data | Source |
|---|---|
| District boundaries | Sri Lanka NSDI — Boundaries GIS service |
| Agroecological zones and soil descriptions | Sri Lanka NSDI — Farming GIS service |
| Rainfall 2024 | CHIRPS v3 |
| Temperature and solar radiation | NASA POWER |
| Historical climate 1991–2020 | NASA POWER |
| Elevation | NASA SRTM via Open Topo Data |
| Historical cultivated crop areas | Sri Lanka Department of Census and Statistics, 2014 census |

## 5. Quality Validation

The validation script confirmed:

- 25 district records preserved.
- 74 dataset columns preserved.
- No missing required numeric values in the selected provisional environmental fields.
- Historical climate calculation consistency checks passed.
- 21 districts have one or more QA review flags.
- 3 districts require priority GIS coverage review.
- 10 districts have GIS coverage below 99%.

**Validation outputs:**
- `day4_quality_review_v0.csv`
- `day4_quality_summary_v0.txt`

## 6. Known Limitations

1. Agroecological boundary coverage is incomplete in some districts.
2. NASA POWER measurements represent a single sample point, not an area-weighted district average.
3. CHIRPS 2024 rainfall is a single-year district raster estimate.
4. NASA historical precipitation and CHIRPS rainfall use different sources and spatial methods.
5. Elevation calculations are based on nine sampled locations per district.
6. Soil information is based on agroecological-zone descriptions rather than a detailed district soil survey.
7. Crop cultivation statistics are historical (2014).
8. Current dominant tree crops are not fully verified.
9. The original generic environmental columns remain unpopulated where equivalent district-wide values have not been validated.

## 7. Recommended Improvements

- Investigate missing GIS coverage, especially Jaffna, Kilinochchi and Batticaloa.
- Calculate area-based district climate statistics where practical.
- Expand CHIRPS rainfall analysis to a multi-year reference period.
- Use a complete DEM raster to generate district elevation bands.
- Obtain detailed soil information from SoilGrids or official soil surveys.
- Obtain more recent district crop cultivation statistics.
- Confirm accepted data quality thresholds with the project mentor.

## 8. Conclusion

An initial district environmental data layer covering all 25 districts has been developed.

The dataset brings together geospatial boundaries, environmental observations, historical climate estimates, elevation measurements, soil descriptions and crop evidence.

All known limitations and review flags are retained.

**The dataset is suitable for provisional development and mentor review. It is not yet approved as a production-ready source for verified carbon removal claims.**