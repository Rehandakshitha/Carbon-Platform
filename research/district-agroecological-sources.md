
# Day 4 — Sri Lanka Agroecological Zone Research

## Objective

Identify the agroecological regions covering
Sri Lanka's 25 administrative districts.

These regions will support environmental
growth modifiers in the Carbon Platform.

## Source 1 — Department of Agriculture

Organization:
Department of Agriculture, Sri Lanka

Dataset:
Agro-Ecological Regions of Sri Lanka

URL:
https://doa.gov.lk/map-gallery/

Data type:
Geographic reference map

Purpose:
Identify climatic and agroecological regions.

## Source 2 — Sri Lanka NSDI

Organization:
Sri Lanka National Spatial Data Infrastructure

Dataset:
Agro Ecological Zones

URL:
https://www.gisapps.nsdi.gov.lk/server/rest/services/SLNSDI/Farming/MapServer/4

Data type:
GIS polygon layer

Useful fields:
- zone
- climatic_zone
- agro_eco_zone
- terrain
- major_soil

## Main Climatic Zones

- Wet Zone
- Intermediate Zone
- Dry Zone

## Example Agroecological Region Codes

- WL2a
- IL1a
- DL1a

These are examples only.

## Important Research Findings

1. Sri Lanka has multiple agroecological regions.
2. Districts may contain several regions.
3. One district should not automatically
   be assigned a single agroecological code.
4. The geographic boundaries must be checked.
5. Missing classifications must not be guessed.

## Proposed Data Collection Method

1. Obtain official district boundary data.
2. Obtain agroecological region polygons.
3. Perform a spatial intersection in Python
   or GIS software.
4. Identify which regions overlap each district.
5. Record the dataset source and version.
6. Validate results against the official map.

## Current Status

Official reference sources identified.

District-to-zone mapping:
Pending spatial verification.

Environmental values:
Not yet collected.
