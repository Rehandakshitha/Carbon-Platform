
# Carbon Platform — Model Design Outline

## 1. Objective

Design a scientifically defensible model to
estimate annual CO2 removals for:

- Individual trees
- Plots
- Farms
- Districts in Sri Lanka

The model will use biological measurements,
environmental data and scientific literature.

All outputs are modelled estimates, not
independently verified carbon credits.

## 2. Model Inputs

### Tree Measurements
- Species
- Tree age or planting date
- Diameter at Breast Height (DBH)
- Tree height
- GPS location or district
- Management and harvesting records

### Species Traits
- Wood density
- Root-to-shoot ratio
- Carbon fraction
- Growth curve parameters
- Stomatal density
- Maximum pore area
- Pore depth

### Environmental Data
- Solar radiation / PAR
- Air temperature
- Relative humidity / VPD
- Rainfall
- Soil moisture
- Soil properties
- Vegetation information (LAI / fAPAR)

Possible sources include field sensors,
NASA POWER, Open-Meteo and satellite data.

Each input must retain its source,
measurement units, timestamp and version.

## 3. Tier 1 — Default Factor Model

Purpose:
Estimate annual removals when detailed
tree measurements are unavailable.

Inputs:
- Species
- Tree count
- Approximate tree age
- Agroecological zone

Method:
Use suitable literature-based factors
adjusted for species, age and location.

Output:
Approximate annual CO2 removal with
a relatively wide uncertainty interval.

Limitation:
The approach cannot capture detailed
tree and site conditions.

## 4. Tier 2 — Allometric Biomass Model

Purpose:
Estimate biomass and annual carbon-stock
changes from tree measurements.

### Step A — Estimate Biomass

General candidate:
Chave et al. (2014)

AGB = 0.0673 × (ρ × D² × H)^0.976

Where:
- AGB = Above-ground biomass (kg)
- ρ = Wood density (g/cm³)
- D = DBH (cm)
- H = Height (m)

Species-specific models will be preferred
when suitable evidence supports them.

Palms and certain plantation crops
require separate equation classes.

### Step B — Calculate Carbon Stock

For an AGB equation:

BGB = AGB × root-to-shoot ratio

Total biomass = AGB + BGB

Carbon stock = Total biomass × carbon fraction

CO2-equivalent stock = Carbon stock × 44/12

Use appropriate, cited IPCC or
species-specific parameters.

Carbon-stock equations must not be
converted as though they output AGB.

### Step C — Estimate Annual Growth

Estimate biomass or carbon-stock change
between two points in time.

Use measured growth where possible
or a suitable species growth curve.

Environmental modifiers may account for:
- Light
- Temperature
- Water availability
- Soil conditions
- Stress

Apply modifiers to the growth process,
not indiscriminately to existing stock.

### Step D — Estimate Net Removal

Account for:
- Growth and carbon-stock changes
- Mortality
- Pruning and harvested biomass
- Fire and other disturbances

Track harvested biomass and its fate
to avoid double counting.

## 5. Tier 3 — Process-Based Physiology

Purpose:
Investigate how sunlight, water,
temperature and stomatal behaviour
affect photosynthesis and carbon capture.

### Component A — Light-Use Efficiency

Estimate gross primary production (GPP)
from absorbed light and environmental
modifiers.

NPP = GPP - plant respiration

Convert suitable fractions of NPP into
woody biomass growth.

### Component B — FvCB Photosynthesis

Estimate leaf-level CO2 assimilation
using biochemical limitations.

Requires:
- PAR
- Leaf temperature
- Intercellular CO2
- Vcmax
- Jmax
- Respiration parameters

### Component C — Stomatal Conductance

Evaluate:
- Medlyn model
- Ball-Berry model

These models describe how stomatal
conductance responds to photosynthesis
and atmospheric moisture conditions.

Couple the stomatal model with FvCB
to estimate leaf gas exchange.

### Component D — Anatomical gmax

Estimate theoretical maximum stomatal
conductance from:
- Stomatal density
- Maximum pore area
- Pore depth

Use gmax as an appropriate anatomical
constraint with consistent gas definitions
and units.

### Component E — Canopy Scaling

Scale leaf-level estimates to a canopy
using suitable LAI and leaf-light models.

Do not interpret leaf CO2 assimilation
as annual whole-tree carbon removal
without additional carbon balance.

## 6. Uncertainty and Validation

Proposed methods:
- Monte Carlo simulation
- Parameter sensitivity analysis
- Comparison with published results
- Tier 2 versus Tier 3 reconciliation

Possible output statistics:
- Median estimate
- 5th percentile
- 95th percentile
- Conservative estimate

When Tier 2 and Tier 3 disagree by more
than the mentor-approved threshold,
flag the result for review.

Proposed threshold in task brief: 30%.

Also calculate a data quality score
using tier, measurement reliability,
sensor availability and missing data.

## 7. Data Processing Architecture

Data collection:
- Manual forms
- CSV uploads
- External APIs
- Simulated or real IoT sensors

Processing layers:
1. Raw data
2. Validated data
3. Curated model-ready data

Suggested technology:
- PostgreSQL / PostGIS
- Python model library
- FastAPI model service
- MQTT for sensor messages

Final implementation decisions
must be approved with the mentor.

## 8. Model Outputs

Each result should contain:

- Tree or plot identifier
- Location and district
- Calculation period
- Model tier
- Annual net CO2 removal estimate
- Lower and upper uncertainty bounds
- Data quality score
- Major assumptions
- Input sources and versions
- Model version
- Calculation timestamp

Results will later support:
- Individual tree records
- Plot and farm summaries
- District-level summaries
- Scenario comparisons
- Carbon Platform visualisations

## 9. Decisions Pending Mentor Review

- Final priority species
- Preferred equation for each species
- Missing species parameters
- IPCC default parameter selection
- Tier 3 calibration feasibility
- Growth modifier calibration
- Uncertainty assumptions
- Tier reconciliation threshold
- Data quality scoring method

## 10. Current Status

Day 3 research and preliminary model
design outline completed.

This is a conceptual design.

No model equations have been approved
for production implementation.

Next stages:
- Day 4: District master data research
- Day 5: Species trait library and mentor review
- Day 11 onwards: Model implementation
