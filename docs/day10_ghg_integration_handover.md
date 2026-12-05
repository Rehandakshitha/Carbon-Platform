# Day 10 - Third-Party GHG Data Integration

## Project
Carbon Platform - District-Level Tree CO2 Absorption Model

## Status
LOCAL PROTOTYPE TESTS PASSED

## Objective
Create a read-only-oriented ingestion interface for
third-party greenhouse gas measurements.

## 1. GHG Data Contract

File:
ghg/schemas/ghg_measurement_v1.schema.json

Supported gases:
- CO2
- CH4
- N2O

Supported measurement types:
- Concentration
- Flux

Fields include:
- Measurement ID
- Provider ID
- Site ID
- UTC timestamp
- Gas
- Measurement type
- Value and unit
- Measurement method
- Uncertainty
- Instrument ID
- Provider version

The contract is provisional.
Real provider agreement is pending.

## 2. Mock GHG Feed

Generator:
python/day10_generate_mock_ghg.py

Output:
ghg/mock/ghg_mock_feed_v1.json

Test records generated: 6

- CO2 concentration
- CH4 concentration
- N2O concentration
- CO2 flux
- CH4 flux
- N2O flux

All records are synthetic test data.

## 3. Database Storage

Database: carbon_platform_dev
Schema: carbon

Table:
carbon.third_party_ghg_measurements

Features:
- UUID primary key
- Provider and instrument information
- Measurement timestamps
- Gas type and measurement type
- Original field values stored in JSONB
- Database CHECK constraints
- Query indexes

Third-party data is stored separately from
modelled tree CO2 removal results.

## 4. Python Ingestion

Script:
python/day10_ingest_ghg.py

Features:
- JSON Schema validation
- PostgreSQL integration
- Parameterized SQL queries
- Batch transactions
- Duplicate detection
- Conflicting-ID detection
- Source payload preservation

Initial ingestion results:
- Valid records: 6
- Inserted records: 6

Second ingestion results:
- New insertions: 0
- Duplicates skipped: 6

## 5. Validation Tests

Script:
python/day10_test_ghg_validation.py

Validation tests passed: 7/7

Test cases:
1. Invalid gas: REJECTED
2. Incorrect unit: REJECTED
3. Negative concentration: REJECTED
4. Missing instrument ID: REJECTED
5. Negative uncertainty: REJECTED
6. Invalid timestamp: REJECTED
7. Negative flux: ACCEPTED

## 6. Database Integrity Tests

Script:
python/day10_test_ghg_database.py

Tests passed: 3/3

- Conflicting measurement ID rejected
- Invalid unit rejected by PostgreSQL
- Original database records preserved

Final verified count:
6 synthetic GHG measurements.

## 7. Important Limitations

- No real third-party provider is connected.
- GHG measurements are synthetic.
- The real provider contract is not approved.
- Supported units are provisional.
- JSONB preserves the source record values,
  not necessarily its original byte formatting.
- Database read-only permissions are not enforced.
- Provider authentication is not implemented.
- Automatic API polling is not implemented.
- Durable retries and outage recovery are pending.
- A 48-hour unattended reliability test
  has not been performed.

## 8. Scientific Restrictions

Third-party GHG measurements must not be
mistaken for modelled tree CO2 removal.

Concentration and flux measurements must not
be treated as total emissions without an
appropriate scientifically validated method.

The platform must not modify or reinterpret
third-party measurement values as verified
carbon credits or removals.

## 9. Conclusion

Day 10 local prototype functionality and
negative/integrity tests passed.

Production readiness and full data-layer
acceptance remain pending.
