
# Carbon Platform – Equation Shortlist

Status: Preliminary research
Purpose: Identify candidate biomass equations for each species class.

## 1. General Tropical Trees

Main candidate:
Chave et al. (2014)

Equation:
AGB = 0.0673 × (ρ × D² × H)^0.976

Inputs:
- DBH (cm)
- Height (m)
- Wood density (g/cm³)

Output:
Above-ground biomass (kg).

Species to investigate:
- Teak
- Mahogany
- Jackfruit
- Mango
- Gliricidia

Selection requirement:
Check species and ecological applicability.
Prefer suitable local species-specific equations when available.


### Teak (Tectona grandis)

Research:
Ounban, Puangchit & Diloksumpun (2016)

Title:
Development of general biomass allometric equations
for Tectona grandis and Eucalyptus camaldulensis
plantations in Thailand.

Equation:
AGB = 0.045 × (D² × H)^0.921

Inputs:
- D = DBH (cm)
- H = Total height (m)

Output:
- Above-ground dry biomass (kg/tree)

Research details:
- Country: Thailand
- Species: Tectona grandis
- Sample: 84 teak trees from 12 datasets
- DBH range: 4.4–41.2 cm
- Height range: 5.5–31.0 m
- R²: 0.975

Limitations:
- Developed using Thai plantation data.
- Not yet validated for Sri Lankan conditions.
- Use outside the published size ranges
  requires caution.
- Does not directly calculate annual CO2 removal.

Source:
https://doi.org/10.1016/j.anres.2015.08.001

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
Compare with Chave (2014) and investigate
Sri Lankan teak equations before final selection.


### Mahogany (Swietenia macrophylla)

Research:
Adinugroho and Sidiyasa (2006),
reported in Krisnawati et al. (2011).

Title:
Swietenia macrophylla King:
Ecology, silviculture and productivity.

Equation:
AGB = 0.048 × D^2.68

Inputs:
- D = DBH (cm)

Output:
- Above-ground biomass (kg/tree)

Research details:
- Country: Indonesia
- Species: Swietenia macrophylla
- Sample size: 30 trees
- DBH range: 14.3–36.9 cm
- Height range: 8.5–25.8 m
- R²: 0.958

Limitations:
- Developed using Indonesian plantation data.
- Not yet validated for Sri Lankan conditions.
- Predictions outside the sampled DBH range
  require caution.
- Estimates biomass stock, not annual CO2 removal.

Sri Lankan evidence:
Marambe et al. (2019) studied carbon stocks
in wet-zone homegardens that included mahogany.
The study used general allometric estimation;
it does not establish this Indonesian equation
as validated for Sri Lanka.

Source:
https://www.cifor-icraf.org/publications/pdf_files/Books/BKrisnawati1104.pdf

Sri Lankan supporting research:
https://doi.org/10.31357/fesympo.v24i0.4343

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
Compare with Chave (2014) and seek
Sri Lankan validation evidence.


### Jackfruit (Artocarpus heterophyllus)

Research:
Saha et al. (2021)

Title:
Allometric biomass models for the most abundant
fruit tree species of Bangladesh:
A Non-destructive approach.

Equation:
TAGB = exp(-0.8971 + 1.9908 × ln(D))

Inputs:
- D = Diameter at Breast Height (cm)

Output:
- Total above-ground biomass (kg/tree)

Research details:
- Country: Bangladesh
- Species: Artocarpus heterophyllus
- Sample size: 47 trees (reported in 2025 review)
- R²: 0.95 (reported in 2025 review)
- Method: Non-destructive biomass estimation

Limitations:
- Developed using Bangladesh tree data.
- Not validated for Sri Lankan conditions.
- Original measurement ranges and correction
  factors must be checked before implementation.
- Estimates biomass stock, not annual CO2 removal.

Sri Lankan supporting research:
Marambe et al. (2019) included jackfruit trees
in a study of wet-zone homegardens.

That study used general allometric estimation;
it does not validate this Bangladesh equation.

Source:
https://doi.org/10.1016/j.envc.2021.100047

Sri Lankan research:
https://doi.org/10.31357/fesympo.v24i0.4343

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
Compare with Chave (2014).
Verify the original study's measurement ranges,
units, correction factors, and applicability
to Sri Lankan jackfruit trees.


### Mango (Mangifera indica)

Research:
Saha et al. (2021)

Title:
Allometric biomass models for the most abundant
fruit tree species of Bangladesh:
A Non-destructive approach.

Equation:
TAGB = exp(-0.2272865 + 1.8017 × ln(D))

Inputs:
- D = Diameter at Breast Height (DBH)
- Confirm measurement units from original methods.

Output:
- Total above-ground biomass (TAGB)
- Confirm output units and any correction factor
  from the original paper before implementation.

Research details:
- Country: Bangladesh
- Species: Mangifera indica
- Method: Non-destructive biomass estimation
- Original sample size, diameter range and
  model statistics: require further verification.

Limitations:
- Developed using Bangladesh tree data.
- Not validated for Sri Lankan conditions.
- Grafted mango orchard trees may require
  a different allometric approach.
- Estimates biomass stock, not annual CO2 removal.

Additional research:
Ganeshamurthy et al. (2016) studied biomass
estimation in grafted mango trees in India.

Their research identified primary branch
girth and number of primary branches
as important predictors.

Main source:
https://doi.org/10.1016/j.envc.2021.100047

Additional source:
https://doi.org/10.5539/jas.v8n8p201

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
- Verify original equation units and measurement ranges.
- Compare with Chave (2014).
- Investigate Sri Lankan mango research.
- Assess separate models for grafted mango trees.


### Gliricidia (Gliricidia sepium)

Research:
Nuwarapaksha et al. (2025)

Title:
Estimation of the total carbon sequestration
potential of coconut-gliricidia mixed cropping
systems in Sri Lanka.

Equation:
TG = (0.0011 × g) - 0.0095

Inputs:
- g = Trunk girth measured 30 cm above
  ground level (cm).
- This is NOT standard DBH.

Output:
- TG = Total carbon stock (Mg C/plant).
- Includes above- and below-ground plant carbon.
- This is NOT an AGB equation.

Research details:
- Country: Sri Lanka
- Location: Lunuwila
- Agroecological zone: Low Country Intermediate
  Zone (IL1a)
- Sample: 20 Gliricidia plants
- Age groups: 5, 10, 15 and 20 years
- R²: 0.90

Limitations:
- Developed in a coconut-Gliricidia
  mixed-cropping system.
- Broader validation across Sri Lankan
  agroecological zones is needed.
- Girth measurement is not standard DBH.
- Equation may give invalid negative values
  for sufficiently small girths.
- Does not directly estimate annual CO2 removal.
- Pruning and harvesting must be considered
  when calculating net carbon removals.

Source:
https://doi.org/10.20517/cf.2024.31

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
- Compare against general tropical tree models.
- Verify supported girth range.
- Investigate applicability outside Lunuwila.
- Assess effects of pruning and harvesting.
- Obtain mentor approval before implementation.


## 2. Palms

Species:
- Coconut
- Arecanut
- Kithul (scope to confirm)

Research requirements:
- Palm-specific biomass equations.
- Height-based models.
- Stem diameter or girth-based models.
- Age-related growth models.

Do not automatically use the Chave DBH equation.

### Coconut (Cocos nucifera)

Research:
Nuwarapaksha et al. (2025)

Title:
Estimation of the total carbon sequestration
potential of coconut-gliricidia mixed cropping
systems in Sri Lanka.

Equation:
TC = (0.0275 × h) + 0.0039

Inputs:
- h = Coconut palm height (metres)

Output:
- TC = Total plant carbon stock (Mg C/palm)
- Includes above-ground and below-ground carbon
- Does NOT directly estimate AGB
- Does NOT directly estimate annual CO2 removal

Research details:
- Country: Sri Lanka
- Location: Lunuwila
- Agroecological zone: IL1a
- Sample size: 45 coconut palms
- Age groups: 10, 20, 30, 40 and 50 years
- R²: 0.92

Limitations:
- Developed using data from one research location.
- Requires validation across other Sri Lankan
  agroecological zones.
- Applicability to younger palms needs assessment.
- Estimates carbon stock, not annual CO2 removal.
- Soil carbon and ground-cover carbon are not
  included in this per-palm equation.

Source:
https://doi.org/10.20517/cf.2024.31

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
- Verify the applicable palm-height range.
- Compare with other coconut biomass equations.
- Evaluate applicability to other districts.
- Determine how annual changes in carbon stock
  and carbon losses will be estimated.
- Obtain mentor approval before implementation.

### Arecanut (Areca catechu)

Research:
Prayogo et al. (2018)

Title:
Allometric Equation for Pinang (Areca catechu)
Biomass and C Stocks.

Equation:
AGB = 0.03883 × H × D^1.2

Inputs:
- H = Palm height (m)
- D = Stem diameter (cm)

Output:
- Above-ground dry biomass (kg/palm)
- NOT total carbon stock
- NOT annual CO2 removal

Research details:
- Country: Indonesia
- Location: Papua
- Species: Areca catechu
- Method: Destructive biomass sampling
- Study also evaluated 18 agroforestry plots
- R²: 0.96

Limitations:
- Developed using Indonesian field data.
- Not validated for Sri Lankan conditions.
- Original measurement ranges and diameter
  measurement convention must be verified.
- Estimates above-ground biomass only.
- Below-ground biomass requires a separate,
  justified estimation method.
- Does not directly calculate annual CO2 removal.

Source:
https://doi.org/10.17503/agrivita.v40i3.1124

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next action:
- Verify exact measurement definitions.
- Check the original study's sample ranges.
- Investigate Sri Lankan arecanut research.
- Evaluate applicability to local conditions.
- Obtain mentor approval before implementation.

## 3. Plantation Crops and Managed Trees

Species:
- Rubber
- Tea shade trees
- Cinnamon coppice

Research requirements:
- Plantation-specific equations.
- Species and management-specific growth.
- DBH, height, girth and age measurements as applicable.
- Harvesting and pruning considerations.

### Rubber (Hevea brasiliensis)

#### Research 1 — Sri Lanka

Authors:
Fernando, Subasinghe & Lokupitiya (2024)

Title:
Allometric models for biomass prediction of
Hevea brasiliensis.

Research location:
Two rubber estates in the low-country wet
zone of Sri Lanka.

Research details:
- Species: Hevea brasiliensis
- 10 mature trees destructively sampled
- Sampled mature trees: 30–31 years old
- Models developed for whole-tree,
  above-ground and stem biomass
- DBH and total height used as predictors
- Age-related DBH and height models also studied

Equation:
Exact coefficients pending verification
from the complete research paper.

Source:
https://doi.org/10.1002/tqem.22099

#### Research 2 — India

Authors:
Brahma et al. (2017)

Title:
Development and evaluation of robust tree
biomass equations for rubber tree
(Hevea brasiliensis) plantations in India.

Equation:
AGB = 1.02 × exp(-3.31 + 0.95 × ln(D² × H))

Inputs:
- D = Stem diameter measured 200 cm
  above ground (NOT standard DBH)
- H = Total tree height

Output:
- Above-ground dry biomass (kg/tree)

Research details:
- Country: India
- Sample size: 67 harvested trees
- Ages: 6, 15, 27 and 34 years
- Model uses diameter and height

Limitations:
- Developed using Indian plantation data.
- Not validated for Sri Lankan conditions.
- Diameter is measured at 2 m above ground,
  not the usual 1.3 m DBH position.
- Confirm exact input units from the
  original study before implementation.
- Estimates biomass stock, not annual CO2
  removal.

Source:
https://doi.org/10.1186/s40663-017-0101-3

#### Additional Sri Lankan Evidence

Munasinghe, Rodrigo & Gunawardena (2014)
developed rubber biomass and carbon models
for wet and intermediate climatic zones
of Sri Lanka.

Source:
https://doi.org/10.1017/S0014479713000410

#### Research Conclusion

Sri Lankan rubber-specific biomass research
is available and should be prioritised
when choosing an equation.

However, the exact coefficients, inputs,
units and validation ranges of the preferred
local model still need to be verified.

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next actions:
- Obtain the complete Sri Lankan study.
- Extract and verify its numerical equations.
- Compare the Sri Lankan and Indian models.
- Check suitability for different rubber ages.
- Include harvesting and biomass losses
  in future net carbon removal calculations.
- Seek mentor approval before implementation.

### Cinnamon (Cinnamomum verum)

Research:
Lakprasad & Navaratne (2012)

Title:
Estimation of carbon sequestration by cinnamon
grown in WL2a agro ecological zone.

Equation:
W = 0.078 × D² × H

Inputs:
- D = Stem diameter
- H = Height
- Exact measurement conventions and units
  require verification.

Output:
- W = Estimated biomass
- Exact biomass component and units must
  be confirmed from the complete methodology.

Research details:
- Country: Sri Lanka
- Location: Low-country wet zone (WL2a)
- Plantation age: 8 years
- Sampling: Three plots of 4 × 4.5 m²
  selected per plantation
- R²: 0.964
- Reported cinnamon wood density: 890 kg/m³

Important findings:
- The study also examined carbon content
  in cinnamon leaves, stems and roots.
- It reported an estimated average CO2
  sequestration of 4.04 t/ha/year for the
  studied cinnamon plantation.
- This value must not be treated as a
  universal annual removal factor.

Limitations:
- Research focused on an eight-year-old
  cinnamon plantation in one agroecological zone.
- Requires validation for other ages and zones.
- Exact input/output units require verification.
- Unclear whether the equation predicts biomass
  per stem or per entire cinnamon bush.
- Frequent stem harvesting changes the
  amount of biomass remaining on the plant.
- Does not directly calculate annual net CO2 removal.

Source:
https://doi.org/10.31357/fesympo.v17i0.658

Additional reference:
Sri Lanka Department of Cinnamon Development
https://cinnamon.gov.lk/about-cinnamon/post-harvest-technology/

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next actions:
- Confirm original equation units.
- Confirm biomass component and measurement level.
- Investigate applicability to other districts.
- Record stem harvesting and regrowth.
- Obtain mentor approval before implementation.

### Tea Shade Trees

Category:
Managed agroforestry trees in tea plantations.

Important:
Tea shade trees are a group of different species,
not one individual species.

Examples in Sri Lanka:

High shade:
- Grevillea robusta
- Albizia moluccana
- Albizia chinensis

Medium shade:
- Gliricidia sepium
- Erythrina lithosperma
- Calliandra calothyrsus

Species selection:
Final priority species must be confirmed
with the project mentor.

#### Research 1 — Grevillea robusta

Authors:
Owate et al. (2018)

Title:
Allometric Equations for Estimating Silk Oak
(Grevillea robusta) Biomass in Agricultural
Landscapes of Maragua Subcounty, Kenya.

Equation:
AGB = 0.248 × DBH² + 6.243 × DBH - 15.45

Inputs:
- DBH = Diameter at Breast Height (cm)

Output:
- Above-ground dry biomass (kg/tree)

Research details:
- Species: Grevillea robusta
- Country: Kenya
- Study area: Maragua Subcounty
- Research covered four agroecological zones
- R²: 0.94 for the selected AGB polynomial

Limitations:
- Developed using Kenyan agricultural data.
- Not validated for Sri Lankan tea plantations.
- Authors discourage use above 40 cm DBH.
- Polynomial predictions can be invalid
  for very small trees.
- Lopping and pollarding affect biomass stocks.
- Does not directly estimate annual CO2 removal.

Source:
https://doi.org/10.1155/2018/6495271

#### Research 2 — Sri Lankan Tea Shade Trees

Authors:
Beddage & Mohotti

Title:
A Compilation of Potential Alternate Shade
Tree Species for Tea Plantations.

Research institution:
Tea Research Institute of Sri Lanka.

Findings:
- Identified high and medium shade species.
- Discussed shade management, including
  pollarding and periodic lopping.
- Supports selecting appropriate species
  for Sri Lankan tea-growing conditions.

Important:
This is species-selection research,
not a biomass equation.

Source:
https://doi.org/10.31357/fesympo.v0i0.1244

#### Additional Sri Lankan Research

Title:
Carbon sequestration potential of
tea plantations in Sri Lanka.

Authors:
Wijeratne, De Costa & Wijeratne (2014)

Institution:
Tea Research Institute of Sri Lanka.

Source:
https://dl-tri.nsf.gov.lk/handle/1/1926

Action:
Review the complete publication for
applicable local biomass equations.

#### Research Conclusion

No single biomass equation should be
applied to all tea shade tree species.

Grevillea robusta has a published
species-specific equation from Kenya.

Local equations and management practices
should be investigated before final selection.

Status:
RESEARCH CANDIDATE — NOT APPROVED

Next actions:
- Confirm priority tea shade species with mentor.
- Identify equations for Albizia and Erythrina.
- Verify applicability to Sri Lankan conditions.
- Document pruning and lopping losses.
- Compare appropriate models with Chave (2014).

## 4. Equation Evaluation Criteria

For every candidate equation, record:

1. Scientific reference.
2. Species.
3. Country and ecological zone.
4. Sample size.
5. Input variables.
6. Input units.
7. Output variable.
8. Output units.
9. R² or RMSE, where reported.
10. Limitations.
11. Applicability to Sri Lanka.
12. Confidence and research gaps.

## 5. Research Gaps

- Equations not found.
- Species with insufficient local research.
- Missing tree measurements.
- Unverified units and coefficients.
- Equations requiring local validation.
- Species requiring mentor confirmation.

## 6. Final Selection

No equation is approved for production until:
- The original publication has been checked.
- Units and output definitions are verified.
- Applicability has been assessed.
- Assumptions and limitations are documented.
- The mentor has reviewed the proposed methodology.


## Day 2 — Final Research Review

### Research Coverage

All 10 priority species or species groups
have been investigated.

### Main Findings

1. General tropical tree equations can
   estimate above-ground biomass.

2. Palms require suitable palm-specific
   estimation methods.

3. Plantation crops require consideration
   of harvesting, pruning and management.

4. Some published equations calculate
   biomass, while others calculate carbon
   stock directly.

5. Biomass stock and carbon stock are
   not the same as annual net CO2 removal.

### Remaining Research Gaps

- Validate candidate equations for Sri Lanka.
- Verify all equation input and output units.
- Confirm applicable tree-size ranges.
- Obtain missing coefficients for rubber.
- Confirm cinnamon biomass measurement level.
- Confirm priority tea shade species.
- Check correction factors for log models.
- Confirm appropriate IPCC defaults.

### Mentor Review Required

- Approve priority species and equation classes.
- Decide when local, regional or general
  equations should be used.
- Approve fallback methods for missing data.
- Review uncertainty and model limitations.

### Final Status

Day 2 literature research and preliminary
equation shortlist completed.

All equations remain research candidates
pending verification and mentor review.

No production model has been implemented.
