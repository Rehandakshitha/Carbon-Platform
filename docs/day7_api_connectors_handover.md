
# Day 7 - Environmental API Connectors Handover

## Project
Carbon Platform - District-Level Tree CO2 Absorption Model

## 1. Objective

Develop reusable Python connectors for NASA POWER and
Open-Meteo to retrieve environmental information.

Requirements:
- API integration
- Request caching
- HTTP error handling and retries
- Data validation
- Test data retrieval for three districts

## 2. Technology Stack

- Python 3.11.9
- requests 2.32.3
- pandas 3.0.6
- NASA POWER API
- Open-Meteo Historical Weather API (ERA5)

## 3. Implemented Connectors

### NASA POWER

File: python/connectors/nasa_power.py

Endpoint:
https://power.larc.nasa.gov/api/temporal/monthly/point

Parameters:
- T2M: air temperature
- ALLSKY_SFC_SW_DWN: solar radiation
- PRECTOTCORR: precipitation

Features:
- Monthly data retrieval
- Coordinate validation
- HTTP retries
- Request timeout
- Response validation
- Seven-day file-based caching
- Unit conversions

Conversions:
- Solar: MJ/m2/day to kWh/m2/day
- Precipitation: mm/day to mm/month

### Open-Meteo

File: python/connectors/open_meteo.py

Endpoint:
https://archive-api.open-meteo.com/v1/archive

Model requested: ERA5

Variables:
- temperature_2m_mean
- precipitation_sum
- shortwave_radiation_sum

Features:
- Historical daily retrieval
- Validation of date coverage
- Monthly aggregation
- Unit validation
- HTTP retries
- Seven-day file-based caching

## 4. Locations Tested

- Colombo: 6.848237, 80.028636
- Kandy: 7.2906, 80.6337
- Anuradhapura: 8.3114, 80.4037

These are representative test points.
They are not district-wide environmental averages.

Period: January to December 2024.

## 5. Test Results

Districts tested: 3
API sources tested: 2

Total monthly source records: 72
Paired monthly comparisons: 36

All 72 source records passed the implemented
structural, completeness and numeric checks.

Caching was successfully tested for both APIs.

## 6. Data Quality Results

Temperature flags: 1
Solar radiation flags: 0
Rainfall flags: 13

Distinct months needing review: 14

The flags indicate substantial differences
between API estimates.

They do not establish which source is correct.

## 7. Annual Precipitation Comparison

Units: mm/year

District       NASA POWER    Open-Meteo
Anuradhapura   1391.69       1499.80
Colombo        1991.72       2987.70
Kandy          1572.82       2052.90

Rainfall discrepancies require additional
scientific and source-method review.

## 8. Generated CSV Files

data/processed/day7_api_samples_2024.csv

data/processed/day7_api_comparison_2024.csv

data/processed/day7_api_quality_review_2024.csv

data/processed/day7_api_annual_summary_2024.csv

## 9. Cache Storage

data/api_cache/nasa_power/

data/api_cache/open_meteo/

Cache keys depend on request parameters.

Cached API responses are stored in JSON files.
The configured cache lifetime is seven days.

## 10. Limitations

- The tested locations are points, not complete
  district-area summaries.
- Different APIs produce different estimates.
- Screening thresholds are provisional.
- Rainfall discrepancies require investigation.
- Source/model versioning needs further review.
- No new measurements were imported into
  PostgreSQL during Day 7.
- Live unattended operation for 48 hours has
  not yet been demonstrated.
- The connectors are tested prototypes, not
  fully validated production data pipelines.

## 11. Remaining Work

- Review major rainfall discrepancies.
- Confirm preferred data source for each variable.
- Add automated connector regression tests.
- Extend tests to failures and cache expiration.
- Record full source/model provenance.
- Integrate validated feeds with the data layer.
- Complete the required long-running reliability test.

## 12. Status

Day 7 connector implementation and
three-district sample testing: COMPLETE.

Scientific source selection and production
acceptance: PENDING REVIEW.
