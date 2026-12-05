
# Day 3 — Tree Physiology Research Notes

## 1. Light-Use Efficiency (LUE)

### Definition

Light-Use Efficiency describes how efficiently
plants use absorbed sunlight to capture carbon
through photosynthesis.

### Main Equation

GPP = εmax × PAR × fAPAR × f(T) × f(VPD)

Where:
- GPP = Gross Primary Production
- εmax = Maximum light-use efficiency
- PAR = Photosynthetically Active Radiation
- fAPAR = Fraction of PAR absorbed
- f(T) = Temperature modifier
- f(VPD) = Atmospheric water-stress modifier

### Difference Between GPP and NPP

GPP measures carbon captured by photosynthesis.

NPP represents GPP minus plant respiration.

Only a portion of NPP becomes additional
long-lived tree biomass.

### Importance to the Carbon Platform

The model can use sunlight, vegetation,
temperature and humidity information to
estimate how environmental conditions
influence carbon capture.

### Potential Data Sources

- NASA POWER: Solar radiation and weather
- MODIS: fAPAR and vegetation information
- IoT sensors: Local light, humidity,
  and temperature measurements

### Limitations

- Parameters require calibration.
- Satellite values may not represent
  individual trees accurately.
- GPP is not annual net CO2 removal.
- Carbon allocation and losses must
  be accounted for separately.

### Reference

NASA MOD17 User Guide:
https://modis-land.gsfc.nasa.gov/pdf/MOD17C61UsersGuideV10Feb2021.pdf

Status:
Preliminary research — not implemented.

## 2. Farquhar–von Caemmerer–Berry (FvCB) Model

### Definition

The FvCB model is a biochemical model
that estimates the rate of CO2 assimilation
through photosynthesis in C3 plant leaves.

Developed by:
Farquhar, von Caemmerer and Berry (1980).

### Simplified Equation

A = min(Ac, Aj) - Rd

Where:
- A = Net leaf CO2 assimilation rate
- Ac = Rubisco-limited assimilation rate
- Aj = RuBP regeneration-limited rate
- Rd = Day respiration rate

Typical output unit:
µmol CO2 / m² leaf area / second

Some model implementations also include a
third limitation called TPU.

### Main Inputs

- Leaf temperature
- Photosynthetically active radiation (PAR)
- Intercellular CO2 concentration (Ci)
- Maximum carboxylation rate (Vcmax)
- Maximum electron transport rate (Jmax)
- Day respiration rate (Rd)

### How It Works

1. Sunlight provides energy for photosynthesis.
2. CO2 enters leaves through stomata.
3. Rubisco helps fix CO2.
4. Electron transport supports the regeneration
   of compounds required for carbon fixation.
5. The limiting process determines the
   photosynthetic assimilation rate.
6. Day respiration is subtracted to obtain
   net leaf assimilation.

### Importance to the Carbon Platform

The FvCB model could help estimate how
environmental conditions influence CO2
assimilation at the leaf level.

It would be part of the proposed Tier 3
physiology-based model.

### Limitations

- Requires biological parameters such as
  Vcmax and Jmax.
- Parameters vary by species and environment.
- Leaf-level estimates are not automatically
  whole-tree annual CO2 removals.
- Requires canopy scaling and carbon balance.
- Not suitable for implementation without
  appropriate calibration and verification.

### Reference

Farquhar, G.D., von Caemmerer, S. & Berry, J.A.
(1980).

A biochemical model of photosynthetic CO2
assimilation in leaves of C3 species.

Planta, 149, 78-90.

DOI:
https://doi.org/10.1007/BF00386231

Status:
Preliminary research — not implemented.

## 3. Stomatal Conductance Models

### What Are Stomata?

Stomata are small openings on plant leaves.

They regulate:
- Carbon dioxide entry
- Water vapour loss
- Gas exchange during photosynthesis

### Stomatal Conductance

Stomatal conductance (gs) measures how
easily gases pass through stomata.

Higher conductance generally allows greater
gas exchange but can increase water loss.

### Medlyn Model

Equation:

gsw = g0 + 1.6 × (1 + g1 / sqrt(VPD)) × A / Cs

Where:
- gsw = Stomatal conductance to water vapour
- g0 = Residual conductance
- g1 = Stomatal sensitivity parameter
- VPD = Vapour pressure deficit (kPa)
- A = Net leaf CO2 assimilation
- Cs = CO2 concentration at leaf surface

The model estimates stomatal behaviour
using photosynthesis and atmospheric dryness.

### Ball-Berry Model

Equation:

gsw = g0 + m × A × hs / Cs

Where:
- m = Empirical slope parameter
- hs = Relative humidity at the leaf surface
       (fraction from 0 to 1)
- A = Net leaf CO2 assimilation
- Cs = CO2 concentration at leaf surface
- g0 = Residual stomatal conductance

The model links stomatal conductance
with photosynthesis and humidity.

### Application in Our Carbon Platform

Potential environmental inputs:
- Air temperature
- Relative humidity
- Atmospheric CO2
- Soil moisture
- Sunlight

Potential data sources:
- NASA POWER
- Open-Meteo
- Field IoT sensors

The stomatal model can be coupled with
the FvCB photosynthesis model.

Both models need species-specific calibration.

### Limitations

- Species parameters may not be available.
- Leaf-level models require canopy scaling.
- Environmental inputs alone are insufficient.
- Soil water stress may require additional rules.
- VPD near zero requires numerical safeguards.
- Stomatal conductance is not annual CO2 removal.

### References

Medlyn et al. (2011).
Reconciling the optimal and empirical
approaches to modelling stomatal conductance.

https://doi.org/10.1111/j.1365-2486.2010.02375.x

Ball, Woodrow & Berry (1987).
A model predicting stomatal conductance
and its contribution to the control of
photosynthesis under different
environmental conditions.

Status:
Preliminary research — not implemented.

## 4. Maximum Stomatal Conductance (gmax)

### Definition

Maximum stomatal conductance (gmax) is the
theoretical maximum capacity of stomata
to allow gas diffusion when fully open.

It depends on stomatal anatomy.

### Important Anatomical Traits

1. Stomatal density (SD)
   Number of stomata per unit leaf area.

2. Maximum pore area (amax)
   Maximum opening area of each stomatal pore.

3. Pore depth (l)
   Depth of the gas diffusion pathway.

### Anatomical Conductance Equation

gmax = (d / v) × (SD × amax) /
       (l + (π / 2) × sqrt(amax / π))

Where:
- d = Gas diffusivity in air (m²/s)
- v = Molar volume of air (m³/mol)
- SD = Stomatal density (stomata/m²)
- amax = Maximum pore area (m²)
- l = Pore depth (m)

For water vapour, gmax is expressed in
mol H2O / m² leaf area / second.

All input measurements must be converted
to consistent SI units.

### Relationship to Medlyn and Ball-Berry

Medlyn and Ball-Berry estimate stomatal
conductance under environmental conditions.

Anatomical gmax represents a theoretical
upper limit.

The conductance quantities must have
matching units and gas definitions before
using gmax as a constraint.

### Application in Our Carbon Platform

Species trait library:
- Stomatal density
- Maximum pore area
- Pore depth
- Scientific source
- Measurement method
- Uncertainty or confidence

Environmental inputs:
- Temperature
- Humidity / VPD
- Soil moisture
- Sunlight

Environmental data may come from APIs
or field sensors.

Anatomical traits must come from scientific
literature or laboratory observations.

### Limitations

- Anatomical gmax is not actual conductance.
- Traits vary within and between species.
- Leaf age and growing conditions can
  affect stomatal characteristics.
- Some traits may be unavailable for
  Sri Lankan priority species.
- The equation does not directly calculate
  annual CO2 removal.
- Species values require source verification
  and uncertainty documentation.

### Reference

Franks, P.J. & Beerling, D.J. (2009).

Maximum leaf conductance driven by CO2
effects on stomatal size and density
over geologic time.

Proceedings of the National Academy
of Sciences, 106(25), 10343–10347.

https://doi.org/10.1073/pnas.0904209106

Status:
Preliminary research — not implemented.
