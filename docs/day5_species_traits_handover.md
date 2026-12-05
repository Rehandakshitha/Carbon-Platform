# Day 5 — Species Trait Library: Research and Handover

**Project:** Carbon Platform — District-Level Tree CO₂ Absorption Model  
**Date:** 10 November 2026  
**Status:** Provisional research package — Pending mentor review

## 1. Objective

Develop a preliminary species trait library for 10 priority tree species or categories to support future biomass, carbon stock and CO₂ absorption calculations.

The research covers scientific identities, basic wood density, possible biomass equations, carbon fractions, root-to-shoot ratios, growth models and stomatal traits.

## 2. Completed Work

### 2.1 Species Identification

Created a structured library containing 10 species/categories.

Scientific names were recorded for eight entries:

- Coconut — *Cocos nucifera*
- Rubber — *Hevea brasiliensis*
- Teak — *Tectona grandis*
- Jackfruit — *Artocarpus heterophyllus*
- Mango — *Mangifera indica*
- Cinnamon — *Cinnamomum verum*
- Gliricidia — *Gliricidia sepium*
- Arecanut — *Areca catechu*

Mahogany and tea shade trees require confirmation of the exact species.

### 2.2 Wood Density Research

Downloaded the Global Wood Density Database v2.2 and matched eight binomial species names.

Extracted database estimates of basic wood specific gravity and retained the supporting record counts and references.

Coconut and arecanut were flagged for palm-specific density interpretation.

**Source:** [Global Wood Density Database v2.2](https://doi.org/10.5281/zenodo.20815517)

### 2.3 Biomass Equations and Carbon Fractions

Identified possible biomass estimation approaches:

| Category | Research status |
|---|---|
| Rubber, Teak, Jackfruit, Mango | Evaluate Chave et al. (2014) |
| Cinnamon, Gliricidia | Management-specific equation review |
| Coconut, Arecanut | Palm-specific equation required |
| Mahogany, Tea shade trees | Species identification required |

Recorded IPCC's 0.47 aboveground forest biomass carbon fraction as a provisional candidate for six woody species.

No equations or carbon fractions have been approved for production use.

**References:**
- [Chave et al. (2014)](https://doi.org/10.1111/gcb.12629)
- [IPCC 2006 Guidelines, Forest Land, Table 4.3](https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/4_Volume4/V4_04_Ch4_Forest_Land.pdf)

### 2.4 Root-to-Shoot Ratio Research

Recorded nine tropical Asian reference categories from IPCC 2019 Refinement, Table 4.4.

These values depend on forest type, ecological zone, forest origin and aboveground biomass density.

No universal species-level root-to-shoot ratios were assigned.

**Source:** [IPCC 2019 Refinement, Forest Land, Table 4.4](https://www.ipcc-nggip.iges.or.jp/public/2019rf/pdf/4_Volume4/19R_V4_Ch04_Forest%20Land.pdf)

### 2.5 Growth Model Research

Identified Chapman–Richards as a candidate growth model for four woody species.

Flagged palms and managed woody species for specialized modelling review.

Growth parameters A, k and p remain uncalibrated because suitable repeated growth measurements have not been provided.

### 2.6 Stomatal Trait Research

Recorded six literature observations:

| Species | Observations |
|---|---:|
| Coconut | 2 variety-specific records |
| Rubber | 4 clone-specific records |

The observations were checked against the respective publication abstracts.

No universal species-wide stomatal densities were assigned. Stomatal pore areas remain unavailable in the approved trait fields.

**References:**
- [Solangi et al. (2010), Coconut](https://www.pakbs.org/pjbot/paper_details.php?id=2449)
- [Akbar and Oktavia (2026), Rubber](https://doi.org/10.22302/ppk.wp.v45i1.1265)

## 3. Final Research Outputs

**Main library:**

`data/species_traits/species_trait_library_v8_evidence_review.csv`

**Supporting evidence and quality reports:**

- `data/species_traits/day5_species_quality_audit_v0.csv`
- `data/species_traits/species_stomatal_evidence_v1_source_review.csv`
- `data/species_traits/ipcc2019_tropical_asia_root_shoot_reference_v0.csv`
- `data/species_traits/species_missing_inputs_v0.csv`

Previous library versions are retained for traceability.

## 4. Quality Audit Results

| Check | Result |
|---|---:|
| Species/categories checked | 10 |
| Scientific identities recorded | 8 |
| Wood-density database matches | 8 |
| Stomatal observations checked | 6 |
| Species with stomatal literature evidence | 2 |
| Species/categories with unapproved models | 10 |

Seven primary trait fields remain unapproved for each category: carbon fraction, root-to-shoot ratio, three growth parameters, stomatal density and stomatal pore area.

The two unresolved scientific identities are separate additional issues.

## 5. Model Design Considerations

The proposed future modelling workflow is:

1. Identify the correct tree species and management type.
2. Collect suitable field measurements such as diameter, height, age and measurement date.
3. Select a scientifically appropriate biomass equation.
4. Estimate aboveground biomass.
5. Estimate belowground biomass where supported.
6. Apply an appropriate carbon fraction to estimate stored carbon.
7. Use repeated observations or a calibrated growth model to estimate changes in carbon stock over time.
8. Account for management activities, harvests, losses and uncertainty when estimating annual net CO₂ removal.

Stomatal traits may support an advanced photosynthesis model, but they cannot independently establish annual CO₂ removal.

## 6. Remaining Limitations

- Two tree categories lack confirmed scientific identities.
- Wood-density estimates require local or application-specific validation.
- Biomass equations have not been validated for the intended planting and management conditions.
- Six IPCC carbon-fraction candidates are not yet approved.
- Root-to-shoot ratios remain unassigned.
- Growth parameters have not been calibrated.
- Stomatal research covers only two species, with clone/variety-specific evidence.
- No approved stomatal pore-area data have been recorded.
- Actual field measurements and repeated observations are not yet available.
- No verified annual tree CO₂ removal values have been calculated.

## 7. Mentor Decisions Required

The project mentor should review and decide:

- **Species identification:** Which mahogany species and tea shade tree species should be included?
- **Biomass methodology:** Which equations are appropriate for woody trees, palms, orchards and pruned trees?
- **Carbon fraction:** When may IPCC default values be used?
- **Belowground biomass:** Which root-to-shoot methods are appropriate for each planting context?
- **Growth curves:** Which model form and data sources should be used to estimate or calibrate A, k and p?
- **Stomatal modelling:** Are stomatal traits required in the initial model or reserved for a later advanced version?
- **Field data:** Which measurements can the company obtain?
- **Approval:** What uncertainty and validation standards are needed before using model outputs?

## 8. Conclusion

A preliminary species trait library covering 10 priority species/categories has been created.

Scientific identities, literature evidence, wood-density estimates, possible biomass methods and relevant research references have been organized into versioned datasets.

Missing values and scientific limitations have been explicitly recorded rather than filled with unsupported assumptions.
