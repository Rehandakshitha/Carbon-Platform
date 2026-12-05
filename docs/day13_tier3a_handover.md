# DAY 13 - TIER 3A LIGHT-USE EFFICIENCY AND NPP

Project: Carbon Platform
Status: LOCAL PROTOTYPE TESTS PASSED
Scientific approval: PENDING
Production readiness: NOT APPROVED

## 1. Objective

Develop a preliminary Tier 3a research model
using light-use efficiency and plant productivity.

Implement:
- Absorbed PAR calculations
- Gross Primary Productivity (GPP)
- Net Primary Productivity (NPP)
- Carbon allocation to biomass pools
- Tier 2 and Tier 3a reconciliation checks

All numerical demonstration inputs are synthetic.

## 2. Available Environmental Data

District master:
data/districts/district_master_v7_climatology_provisional.csv

District records: 25

Available variables include:
- Solar radiation
- Temperature
- Rainfall

The dataset includes 2024 measurements and
1991-2020 climatological estimates.

Day 8 MODIS NDVI and LAI files were located.

A direct fAPAR dataset was not verified.

Total solar radiation must not be treated
as measured PAR without an appropriate
conversion method and provenance.

## 3. Light-Use Efficiency Model

File:
python/day13_lue_gpp.py

Equations:

APAR = PAR * fAPAR

GPP = APAR * epsilon_max
      * temperature_scalar
      * water_scalar

Synthetic inputs:

PAR: 8 MJ/m2/day
fAPAR: 0.60
Maximum GPP efficiency: 1.20 g C/MJ
Temperature scalar: 0.90
Water scalar: 0.85

Results:

APAR: 4.8 MJ/m2/day
Effective efficiency: 0.918 g C/MJ
GPP: 4.4064 g C/m2/day

All parameters require scientific review
before use with real species or districts.

## 4. Net Primary Productivity Model

File:
python/day13_npp_model.py

Equations:

NPP = GPP * carbon_use_efficiency

Autotrophic respiration = GPP - NPP

Synthetic carbon use efficiency: 0.50

Results:

GPP: 4.4064 g C/m2/day
Respiration: 2.2032 g C/m2/day
NPP: 2.2032 g C/m2/day

NPP and GPP represent different quantities.
Autotrophic respiration must not be
subtracted twice.

## 5. Biomass Allocation

File:
python/day13_biomass_allocation.py

Synthetic allocation assumptions:

Wood: 40%
Foliage: 35%
Roots: 25%

Demonstration area: 10 m2
Demonstration duration: 365 days

Results:

Total NPP carbon: 8.041680 kg C

Wood: 3.216672 kg C
Foliage: 2.814588 kg C
Roots: 2.010420 kg C

Wood allocation CO2 mass equivalent:
11.794464 kg CO2

Allocated carbon is NOT necessarily
retained carbon stock.

Turnover, mortality and other carbon
transfers remain unmodelled.

## 6. Tier 2 vs Tier 3a Reconciliation

File:
python/day13_reconciliation.py

The model checks compatibility before
calculating percentage differences.

Required compatibility includes:
- Quantity or metric
- Carbon accounting pool
- Units
- Entity identifier
- Time period

Existing synthetic outputs:

Tier 2:
65.94 kg CO2/year
Living-biomass stock change

Tier 3a:
11.79 kg CO2 over 365 days
Wood NPP allocation

Result:
BLOCKED - INCOMPATIBLE QUANTITIES

These outputs cannot be directly
compared as equivalent carbon estimates.

## 7. Reconciliation Arithmetic Tests

Using matching synthetic quantities:

Case 1:
Tier 2 = 100
Tier 3a = 120

Difference = 20%
Status = NO_FLAG

Case 2:
Tier 2 = 100
Tier 3a = 145

Difference = 45%
Status = REVIEW

Provisional review threshold: 30%

These are arithmetic tests, not scientific
reconciliation between calibrated models.

## 8. Unit Testing

LUE/GPP tests: 13 passed
NPP tests: 14 passed
Allocation tests: 14 passed
Reconciliation tests: 15 passed

TOTAL: 56
PASSED: 56
FAILED: 0

Test command:

python -m unittest discover -s python -p "day13_test_*.py" -v

All local mathematical and software tests passed.

No independent scientific field validation
was performed.

## 9. Outstanding Work

- Obtain validated PAR and fAPAR inputs.
- Source approved maximum LUE parameters.
- Calibrate temperature and water scalars.
- Obtain approved carbon use efficiency.
- Validate species biomass allocations.
- Account for biomass turnover and losses.
- Match Tier 2 and Tier 3a carbon pools.
- Match the same tree/plot and time period.
- Confirm compatible area and units.
- Compare scientifically equivalent outputs.
- Obtain mentor approval for review thresholds.
- Perform independent scientific validation.
- Conduct uncertainty and sensitivity analysis.

## 10. Scientific Restrictions

GPP is not NPP.

NPP is not automatically carbon stored
in long-lived tree biomass.

Wood allocation is not automatically
retained carbon stock.

Retained carbon stock change is not
automatically verified atmospheric
net CO2 removal.

No carbon credits or verified removal
estimates are claimed.

## 11. Conclusion

Day 13 local Tier 3a research prototype
development was completed successfully.

Four Python modules were developed and
all 56 unit tests passed.

The system demonstrated:
- LUE and GPP calculations
- NPP calculations
- Biomass allocation
- Safe reconciliation checks

Scientific calibration, genuine Tier 2/3a
reconciliation and production readiness
remain pending.
