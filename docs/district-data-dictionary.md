
# Day 4 — District Data Dictionary

## Objective

Create a preliminary environmental dataset
covering all 25 administrative districts
of Sri Lanka.

The dataset will support the Carbon Platform's
tree growth and CO2 removal models.

## Required Fields

| Field | Description | Unit |
|---|---|---|
| district_name | District name | Text |
| province | Province name | Text |
| agroecological_zones | Zones overlapping district | Codes |
| annual_rainfall_mm | Mean annual rainfall | mm/year |
| monthly_rainfall | Monthly rainfall pattern | mm/month |
| mean_temperature_c | Mean air temperature | °C |
| elevation_m | Representative elevation | m |
| solar_radiation | Mean solar radiation | Document unit |
| soil_classes | Soil classifications | Text |
| dominant_tree_crops | Important tree crops | Text |

## Data Provenance

Every environmental field must document:

- Source organization
- Dataset name
- Source URL
- Reference period
- Spatial coverage
- Unit
- Extraction or calculation method
- Date accessed
- Data quality or limitations

## Potential Sources

Administrative districts:
Department of Census and Statistics
https://www.statistics.gov.lk/

Agroecological regions:
Department of Agriculture, Sri Lanka
https://doa.gov.lk/

Weather and solar radiation:
NASA POWER
https://power.larc.nasa.gov/

Soil:
ISRIC SoilGrids
https://soilgrids.org/

Elevation:
Copernicus DEM or SRTM

## Important Rules

1. Do not invent missing environmental values.
2. Use authoritative or documented datasets.
3. Record units and reference periods.
4. A district may overlap several climate zones.
5. A single weather API location is not
   automatically a district-wide average.
6. Keep missing data blank and document gaps.
7. Do not confuse tree traits with
   district environmental data.

## Status

Data dictionary structure prepared.

Environmental values:
Pending collection and verification.
