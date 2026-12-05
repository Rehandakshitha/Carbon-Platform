# DAY 14 - TIER 3B PHYSIOLOGICAL MODEL HANDOVER

Project: Carbon Platform
Module: Tree Carbon Absorption Research Models
Status: LOCAL PROTOTYPE TESTS PASSED
Scientific approval: PENDING
Production readiness: NOT APPROVED

## 1. Objective

Develop the preliminary Tier 3b physiological
model covering:

- Medlyn stomatal conductance
- Anatomical maximum conductance (gmax)
- FvCB leaf photosynthesis
- Coupled leaf gas exchange
- Sensitivity analysis

All model demonstration inputs are synthetic.

## 2. Existing Data Review

Previous model files checked: 5/5 available.

District climate records: 25.

Available district information includes:
- Rainfall
- Temperature
- Solar radiation

Direct leaf-level VPD and CO2 observations
were not confirmed in the district master.

Existing stomatal research files:

1. species_stomatal_evidence_v0.csv
   Records: 6

2. species_stomatal_evidence_v1_source_review.csv
   Records: 6

3. species_trait_library_v7_stomata_research.csv
   Records: 10

Research evidence includes published
stomatal-density values for coconut and rubber.

However, pore-area fields were blank
in the reviewed source-evidence records.

Maximum pore area and pore depth were
not confirmed as approved measurements.

The reviewed records were marked
not approved for model use.

## 3. Medlyn Stomatal Conductance

Python module:
python/day14_medlyn_stomatal.py

Equation:

gsw = g0 + 1.6 * (1 + g1/sqrt(VPD)) * An/Cs

Units:

gsw: mol H2O/m2 leaf/s
An: umol CO2/m2 leaf/s
Cs: umol CO2/mol air
VPD: kPa

Synthetic demonstration:

Net assimilation: 10 umol CO2/m2/s
CO2 at leaf surface: 420 umol/mol
VPD: 1.5 kPa
g0: 0.01 mol H2O/m2/s
g1: 4 sqrt(kPa)

Result:

gsw = 0.172514 mol H2O/m2/s

Unit tests passed: 16/16.

## 4. Anatomical Maximum Conductance

Python module:
python/day14_anatomical_gmax.py

Uses a Franks-Beerling-style
diffusion approximation.

Inputs:

Stomatal density: 200 stomata/mm2
Maximum pore area: 20 um2
Pore depth: 10 um

All inputs are synthetic.

Result:

gmax = 0.292335 mol H2O/m2/s

The independent synthetic Medlyn result
was below the estimated anatomical limit.

Unit tests passed: 17/17.

Physical constants are illustrative
near a fixed reference temperature.

## 5. FvCB Photosynthesis Model

Python module:
python/day14_fvcb_photosynthesis.py

Reference temperature: 25 C.

Model calculates:

- Electron transport rate J
- Rubisco-limited assimilation Ac
- Electron-limited assimilation Aj
- Net assimilation An

Equation:

An = min(Ac, Aj) - Rd

Synthetic results:

J = 122.685362
Ac = 19.165517
Aj = 19.909099
An = 17.665517

Limiting process: RUBISCO

Unit tests passed: 23/23.

Important limitations:

- No temperature-response functions
- No triose phosphate utilization limitation
- No mesophyll conductance treatment
- Synthetic biochemical parameters only

## 6. Integrated Leaf Gas Exchange

Python module:
python/day14_integrated_leaf_model.py

Integrated components:

1. FvCB photosynthesis
2. Medlyn stomatal conductance
3. Anatomical gmax constraint

The module solves a simplified CO2 balance
using numerical bisection.

Equation:

An = gsc * (Cs - Ci)

Where:

gsc = min(Medlyn gsw, anatomical gmax) / 1.6

The integration tests verified:

- Numerical convergence
- CO2 supply and demand balance
- Internal CO2 constraints
- Anatomical conductance limit
- Light response
- VPD response
- Input validation

Unit tests passed: 18/18.

The dark/no-positive-assimilation branch is
reported separately and is not a complete
coupled nighttime gas-exchange solution.

## 7. Sensitivity Analysis

Python module:
python/day14_leaf_sensitivity.py

Generated files:

data/processed/day14_leaf_sensitivity.csv

data/processed/day14_vpd_sensitivity.png

data/processed/day14_light_sensitivity.png

Synthetic VPD sensitivity results:

VPD 0.5 kPa: An = 19.3300
VPD 1.0 kPa: An = 19.3300
VPD 1.5 kPa: An = 19.3300
VPD 2.0 kPa: An = 19.3263
VPD 3.0 kPa: An = 18.7655

Units for An:
umol CO2/m2 leaf/s

The low-VPD plateau is consistent with
the active anatomical conductance constraint
in this synthetic model.

No field-based sensitivity validation
has been performed.

## 8. Unit Testing

Medlyn: 16 tests passed

Anatomical gmax: 17 tests passed

FvCB: 23 tests passed

Integrated leaf model: 18 tests passed

TOTAL TESTS: 74
PASSED: 74
FAILED: 0

Test command:

python -m unittest discover -s python -p "day14_test_*.py" -v

All local unit tests passed.

Unit-test success confirms expected
software behaviour for the tested cases,
not scientific validation of the model.

## 9. Outstanding Scientific Requirements

- Approved species-specific g0 and g1 values
- Measured leaf-level VPD
- Validated atmospheric and leaf CO2 inputs
- Maximum pore area measurements
- Stomatal pore depth measurements
- Species-specific Vcmax and Jmax
- Temperature-response calibration
- Leaf boundary-layer conductance
- Field gas-exchange measurements
- Independent experimental validation
- Canopy and tree-level scaling
- Consistent daily and annual integration
- Carbon allocation and retention accounting
- Uncertainty and parameter sensitivity analysis
- Scientific and mentor approval

## 10. Scientific Restrictions

All numerical inputs are synthetic.

Leaf photosynthesis is not automatically
whole-tree carbon absorption.

Instantaneous leaf CO2 assimilation is
not annual net carbon removal.

The physiological model is not calibrated
for any Sri Lankan species.

No scientifically verified carbon-removal
estimates or carbon-credit claims are made.

## 11. Conclusion

Day 14 local prototype development completed.

The project now includes:

- Medlyn conductance calculations
- Anatomical gmax calculations
- FvCB photosynthesis calculations
- Integrated leaf CO2 balance
- Light and VPD sensitivity analysis
- Unit tests and output validation

74 of 74 unit tests passed.

The model remains a research prototype
pending scientific calibration, additional
physiological inputs and field validation.

Next milestone:

Day 15 - Monte Carlo uncertainty,
sensitivity analysis, conservative
estimates and data quality scoring.
