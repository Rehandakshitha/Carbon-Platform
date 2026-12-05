# Day 8 — Environmental Connectors Handover

Generated: 2026-11-16T14:34:28.981258+00:00

## Project
Carbon Platform — District-Level Tree CO₂ Absorption Model

## Test Location
- Name: Colombo_Test_Point
- Latitude: 6.848237
- Longitude: 80.028636
- Year: 2024
- Geometry: Single test point, not an actual farm plot

## Extracted Environmental Data

| Variable | Result | Source |
|---|---:|---|
| Annual precipitation | 3147.85 mm | CHIRPS v3 |
| Point elevation | 29.0 m | SRTM via Open Topo Data |
| Soil pH (0–5 cm) | Unavailable | SoilGrids WCS |
| Accepted NDVI mean | 0.6456 | MOD13Q1 |
| Accepted LAI mean | 1.4000 | MOD15A2H |

## Satellite Quality Checks

- NDVI: 9/23 observations accepted.
- LAI: 20/46 observations accepted.
- NDVI uses approximately 250 m pixels.
- LAI uses approximately 500 m pixels.
- Reported means are based on accepted observations only.
- These are not time-weighted annual means.

## Connector Status

- SoilGrids WCS connection: Tested.
- SoilGrids pH extraction: Tested; exact test point unavailable.
- CHIRPS raster extraction: Tested, 12 monthly rasters.
- SRTM elevation API: Tested, including caching.
- MODIS NDVI fallback: Tested.
- MODIS LAI fallback: Tested.
- Point-based environmental integration: Tested.

## Validation

- Monthly rainfall data consistency: PASS.
- NDVI CSV and summary consistency: PASS.
- LAI CSV and summary consistency: PASS.
- Satellite and profile coordinate consistency: PASS.
- Missing-data preservation: PASS.
- Quality-flag validation: PASS.

## Important Limitations

1. This is a point-based prototype, not plot-wide extraction.
2. No real farm or plot polygon has been supplied or tested.
3. SoilGrids pH at the requested coordinate is unavailable.
4. NDVI and LAI come from different MODIS pixel footprints.
5. Satellite quality filtering reduces the temporal sample.
6. Soil estimates and remote-sensing measurements require scientific review.
7. SoilGrids numeric properties beyond pH have not been extracted.
8. A true local DEM raster has not been processed for slope or aspect.
9. No 48-hour unattended Day 8 connector test has been performed.
10. PostgreSQL has not been modified.

## Remaining Work

- Build a reusable GeoJSON polygon-based plot extraction script.
- Test with a real farm/plot boundary.
- Define plot-wide versus point-proxy spatial aggregation.
- Implement or document missing SoilGrids numeric properties.
- Perform mentor review and appropriate operational testing.

## Final Status

POINT-BASED CONNECTORS: VALIDATED LOCALLY

PLOT-LEVEL EXTRACTION: NOT YET COMPLETE

SCIENTIFIC REVIEW: REQUIRED

All results remain PROVISIONAL.
