# DAY 11 - TREE CO2 ABSORPTION MODEL
## Carbon Platform Internship Project

Status: LOCAL DEVELOPMENT PROTOTYPE COMPLETE
Scientific approval: PENDING
Production readiness: NOT APPROVED

---

## 1. Objective

Develop preliminary Python calculation modules
for estimating tree biomass, stored carbon,
CO2-equivalent stock, and stock changes over time.

Implement a Tier 1 literature-factor calculation
interface and a Tier 2 candidate allometric model.

All demonstrations use hypothetical or synthetic
inputs. No real tree measurements were processed.

---

## 2. Existing Data Review

Database: carbon_platform_dev
Schema: carbon

Species records: 10
Species-trait records: 18
Registered tree records: 0

Day 5 species-trait research CSV:
data/species_traits/species_trait_library_v8_evidence_review.csv

Trait records require review for scientific
suitability and approval before production use.

---

## 3. Python Modules Created

### 3.1 Aboveground Biomass

File:
python/day11_biomass_model.py

Candidate equation:
AGB = 0.0673 * (rho * D^2 * H)^0.976

Reference:
Chave et al. (2014)

Input units:
- Wood density: g/cm3
- DBH: cm
- Tree height: m

Output:
Aboveground dry biomass, kg

Equation selection must be checked for species
and management conditions. Palms require
appropriate palm-specific equations.

### 3.2 Carbon Stock

File:
python/day11_carbon_stock.py

Calculations:
BGB = AGB * root_to_shoot_ratio

Total biomass = AGB + BGB

Carbon stock = Total biomass * carbon_fraction

CO2 mass equivalent = Carbon stock * 44/12

Root-to-shoot ratio and carbon fraction must
have appropriate provenance and approval.

### 3.3 Annual Stock Change

File:
python/day11_annual_stock_change.py

Compares two measurements of the same tree
at different dates.

Calculations:
Stock change = Current stock - Previous stock

Annualized stock change =
Stock change / elapsed years

Annualization convention:
365.25 days per year.

This does not independently establish
annual net CO2 removal.

### 3.4 Growth Curve

File:
python/day11_growth_curve.py

Candidate equation:
B(t) = A * (1 - exp(-k*t))^p

Chapman-Richards growth curve.

Current demonstration parameters are synthetic.
No species-specific coefficients are approved.

For this prototype, the predicted biomass
represents aboveground dry biomass.

### 3.5 Tier 1 Model

File:
python/day11_tier1_model.py

Tier 1 estimates use:
Tree count * literature annual factor

Real literature factors remain pending.

The prototype blocks calculations when required
inputs or review status are insufficient.

Synthetic example:
20 hypothetical trees

Lower:   200 kg CO2/year
Central: 300 kg CO2/year
Upper:   400 kg CO2/year

These are artificial arithmetic examples,
not scientifically validated estimates or
statistical confidence intervals.

No automatic tier-selection engine or
database integration was implemented today.

---

## 4. Test Results

### Aboveground Biomass
File: python/day11_test_biomass.py
Tests passed: 6

### Carbon Stock
File: python/day11_test_carbon_stock.py
Tests passed: 7

### Annual Stock Change
File: python/day11_test_annual_stock_change.py
Tests passed: 9

### Growth Curve
File: python/day11_test_growth_curve.py
Tests passed: 10

### Tier 1
File: python/day11_test_tier1_model.py
Tests passed: 9

TOTAL TESTS: 41
PASSED: 41
FAILED: 0

Command used:
python -m unittest discover -s python -p "day11_test_*.py" -v

All local mathematical and software tests passed.

These are not a substitute for validation
against independent scientific field data.

---

## 5. Demonstration Results

### Carbon Stock Example

Wood density: 0.60 g/cm3
DBH: 30 cm
Height: 12 m

Root-to-shoot ratio: 0.20
Carbon fraction: 0.47

Aboveground biomass: 353.27 kg
Belowground biomass: 70.65 kg
Total biomass: 423.93 kg
Stored carbon: 199.25 kg C
CO2 stock equivalent: 730.57 kg CO2

### Annual Stock Change Example

Previous CO2 stock: 672.67 kg
Current CO2 stock: 730.57 kg

Stock increase: 57.91 kg CO2
Annualized change: 57.95 kg CO2/year

### Growth Curve Example

Synthetic Chapman-Richards parameters:
A = 1000 kg
k = 0.10/year
p = 2.0

Age 5 AGB: 154.82 kg
Age 6 AGB: 203.57 kg

Annualized CO2 stock increase:
100.82 kg CO2/year

All examples are illustrative only.

---

## 6. Important Limitations

- No real tree measurements were processed.
- No scientifically approved growth coefficients.
- No approved species-level Tier 1 factors.
- Root-to-shoot assumptions are provisional.
- Carbon-fraction assumptions need review.
- Equation applicability must be confirmed.
- Palm-specific allometry is not implemented.
- District environmental modifiers are pending.
- Mortality and disturbance losses are pending.
- Formal net-removal accounting is pending.
- Statistical uncertainty analysis is pending.
- Independent field validation is pending.
- Tree database integration is pending.
- Mentor scientific sign-off is pending.

---

## 7. Scientific Interpretation

Carbon stock is not annual CO2 removal.

An increase in modelled carbon stock is not
automatically verified net CO2 removal.

Net-removal calculations require the applicable
accounting boundary, losses and validated
methods.

Results must not be presented as verified
carbon credits or measured third-party GHG data.

---

## 8. Next Development Priorities

1. Add appropriate district/site modifiers.
2. Implement explicit mortality and loss accounting.
3. Obtain and validate scientific parameters.
4. Integrate model inputs with existing data tables.
5. Add uncertainty and sensitivity analysis.
6. Validate against independent reference data.
7. Obtain scientific mentor approval.

---

## 9. Conclusion

The Day 11 local model prototype and all
41 software tests were completed successfully.

Scientific validation, production approval,
and a defensible annual net CO2-removal
estimate remain outstanding.
