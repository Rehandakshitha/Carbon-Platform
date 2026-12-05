
# Carbon Platform – Project Glossary

## 1. Tree Measurements

### DBH (Diameter at Breast Height)
The diameter of a tree trunk measured at a standard height above the ground. It is an important input for estimating tree biomass.

Unit: centimetres (cm).

### Tree Height
The vertical height of a tree, generally measured from the ground to its top.

Unit: metres (m).

### Wood Density
The mass of dry wood per unit volume of wood. It is an important species-specific input in biomass calculations.

Unit: g/cm³.

### Biomass
The dry organic mass of a tree, including its trunk, branches, leaves and roots.

Unit: kilograms (kg) or tonnes (t).

## 2. Biomass and Carbon

### AGB (Above-Ground Biomass)
The biomass of all tree components above the ground, including trunk, branches and leaves.

### BGB (Below-Ground Biomass)
The biomass of the tree's roots below the ground.

### Root-to-Shoot Ratio
The ratio between below-ground biomass and above-ground biomass.

Formula: BGB / AGB.

### Allometry
The relationship between measurable tree characteristics, such as DBH and height, and characteristics that are harder to measure directly, such as biomass.

### Allometric Equation
A mathematical equation used to estimate tree biomass or volume from measurements such as DBH, height and wood density.

### Carbon Fraction
The proportion of dry biomass that consists of carbon.

The project brief mentions an IPCC default of 0.47 or a species-specific value. The final parameter must be confirmed against the relevant source.

### Carbon Stock
The amount of carbon stored in a tree or vegetation system at a particular point in time.

### CO₂ Equivalent (CO₂e)
A common unit used to express greenhouse gas quantities as equivalent amounts of carbon dioxide.

Carbon-to-CO₂ conversion:

CO₂ = Carbon × 44/12

### Annual CO₂ Removal
The amount of CO₂ removed from the atmosphere through net biomass growth over a year, after accounting for relevant losses.

Important: Carbon stock is not the same as annual CO₂ removal.

## 3. Environmental and Biological Factors

### Agro-Ecological Zone
A geographical area classified according to environmental and agricultural characteristics, such as climate, rainfall and soil conditions.

### PAR (Photosynthetically Active Radiation)
The portion of sunlight used by plants for photosynthesis.

### fAPAR
The fraction of incoming photosynthetically active radiation absorbed by vegetation.

### LAI (Leaf Area Index)
The amount of leaf area relative to the ground area covered by the vegetation.

### VPD (Vapour Pressure Deficit)
A measure of how much moisture the air could take up. High VPD can cause plants to close their stomata and reduce photosynthesis.

### Stomata
Small pores on plant leaves that regulate gas exchange, including CO₂ intake and water vapour loss.

### Stomatal Conductance
A measure of how easily gases move through the stomata.

### gmax
The maximum possible stomatal conductance, constrained by the anatomical properties of the stomatal pores.

### GPP (Gross Primary Production)
The total rate at which plants capture carbon through photosynthesis.

### NPP (Net Primary Production)
The carbon remaining after plants use some of the captured carbon for their own respiration.

Simplified relationship:

NPP = GPP - Plant Respiration

### Carbon Use Efficiency (CUE)
The proportion of gross primary production remaining as net primary production.

## 4. Model Concepts

### Tier 1 – Default Factors
An estimation method using documented species-specific annual absorption factors and age classes, adjusted for the relevant agro-ecological zone.

Used when detailed tree measurements are unavailable.

### Tier 2 – Allometric Biomass Model
An estimation method using DBH, tree height, wood density and biomass equations, together with environmental growth modifiers.

This is the primary production tier in the project.

### Tier 3 – Process-Based Model
An advanced approach using plant physiology, photosynthesis, stomatal behaviour and environmental sensor data.

This is a research prototype in the project.

### Growth Modifier
A factor used to adjust potential tree growth according to environmental conditions such as light, temperature, water availability and stress.

### Mortality
The loss of living trees through death.

### Net Removal
The estimated CO₂ removal after subtracting relevant losses from growth, including mortality, pruning, harvesting and fire.

### Confidence Interval
A range representing uncertainty around a model estimate.

The project requires a 90% confidence interval.

### Conservative Estimate
A cautious estimate based on the lower end of the model's uncertainty range.

### Data Quality Score
A score from 0 to 100 representing the reliability and completeness of the information used in a model result.

## 5. Data Engineering Concepts

### Data Provenance
Information describing where a dataset or measurement came from, including its source, version, timestamp and units.

### Raw Data
Data stored in its original, untouched form.

### Validated Data
Data that has passed validation checks or has been flagged for problems.

### Curated Data
Cleaned and structured information prepared for modelling and analysis.

### IoT (Internet of Things)
Physical devices and sensors that collect and transmit environmental or tree measurements.

### MQTT
A lightweight messaging protocol used to transfer data between IoT devices and applications.

### API (Application Programming Interface)
A mechanism that allows software systems to communicate and exchange information.

### PostGIS
A PostgreSQL extension that supports storing and analysing geographical information.

---

## Important Project Principle

All model outputs are estimates, not verified carbon credits.

Every result must retain its source, model tier, input information, uncertainty and data-quality information.
