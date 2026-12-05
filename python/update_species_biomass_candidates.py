
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "species_traits"

INPUT = (
    FOLDER /
    "species_trait_library_v2_wood_density_candidates.csv"
)

OUTPUT = (
    FOLDER /
    "species_trait_library_v3_model_candidates.csv"
)

CHAVE_URL = "https://doi.org/10.1111/gcb.12629"

IPCC_URL = (
    "https://www.ipcc-nggip.iges.or.jp/public/"
    "2006gl/pdf/4_Volume4/V4_04_Ch4_Forest_Land.pdf"
)

# 1. Load the previous version
df = pd.read_csv(INPUT, keep_default_na=False)

if len(df) != 10:
    raise ValueError("Expected 10 records")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate tree categories")

# 2. Add new research columns
text_columns = [
    "biomass_model_reference",
    "biomass_required_inputs",
    "biomass_model_review_note",
    "carbon_fraction_reference",
    "carbon_fraction_review_status"
]

for col in text_columns:
    if col in df.columns:
        raise ValueError(f"Column exists: {col}")
    df[col] = ""

numeric_col = "ipcc_carbon_fraction_candidate"

if numeric_col in df.columns:
    raise ValueError("Candidate column already exists")

df[numeric_col] = pd.Series(
    pd.NA, index=df.index, dtype="Float64"
)

# 3. Group trees by modelling requirements
ordinary_woody = {
    "Rubber", "Teak", "Jackfruit", "Mango"
}

managed_woody = {
    "Cinnamon", "Gliricidia"
}

palms = {
    "Coconut", "Arecanut"
}

unresolved = {
    "Mahogany", "Tea shade trees"
}

# 4. Assign research candidates
for index, row in df.iterrows():

    name = row["common_name"]

    if name in ordinary_woody:

        df.at[
            index, "biomass_equation_candidate"
        ] = "CHAVE_2014_EVALUATE"

        df.at[
            index, "biomass_model_reference"
        ] = CHAVE_URL

        df.at[
            index, "biomass_required_inputs"
        ] = (
            "DBH_cm; total_height_m; "
            "wood_density_g_cm3"
        )

        df.at[
            index, "biomass_model_review_note"
        ] = (
            "Candidate tropical woody-tree equation. "
            "Check species, plantation/orchard "
            "conditions, and measurement suitability."
        )

    elif name in managed_woody:

        df.at[
            index, "biomass_equation_candidate"
        ] = "MANAGEMENT_SPECIFIC_REVIEW"

        df.at[
            index, "biomass_model_review_note"
        ] = (
            "Pruning, coppicing or multiple stems "
            "may require a dedicated biomass model."
        )

        df.at[
            index, "biomass_required_inputs"
        ] = (
            "Stem measurements; management history; "
            "species-appropriate equation"
        )

    elif name in palms:

        df.at[
            index, "biomass_equation_candidate"
        ] = "PALM_SPECIFIC_MODEL_REQUIRED"

        df.at[
            index, "biomass_model_review_note"
        ] = (
            "Use a scientifically supported "
            "palm-specific biomass approach."
        )

        df.at[
            index, "biomass_required_inputs"
        ] = (
            "Palm species; appropriate stem/height "
            "measurements; validated palm equation"
        )

    elif name in unresolved:

        df.at[
            index, "biomass_equation_candidate"
        ] = "SPECIES_ID_REQUIRED"

        df.at[
            index, "biomass_model_review_note"
        ] = "Confirm exact species with mentor."

    else:
        raise ValueError(f"Unexpected species: {name}")

    # 5. Record an IPCC default as a candidate,
    # not as an approved species-specific value.
    if name in ordinary_woody | managed_woody:

        df.at[
            index, numeric_col
        ] = 0.47

        df.at[
            index, "carbon_fraction_reference"
        ] = IPCC_URL

        df.at[
            index, "carbon_fraction_review_status"
        ] = "IPCC_FOREST_DEFAULT_APPLICABILITY_REVIEW"

    else:

        df.at[
            index, "carbon_fraction_review_status"
        ] = "FURTHER_RESEARCH_REQUIRED"

# 6. Validate results
if df[numeric_col].notna().sum() != 6:
    raise ValueError("Incorrect candidate count")

if OUTPUT.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT}"
    )

# 7. Save a new version
df.to_csv(OUTPUT, index=False)

# 8. Display summary
print("=== DAY 5: BIOMASS METHOD RESEARCH ===")

print("Total species/categories:", len(df))
print("Woody-tree equation candidates:", 4)
print("Managed woody species for review:", 2)
print("Palms requiring separate models:", 2)
print("Unresolved species identities:", 2)

print(
    "IPCC carbon fraction candidates:",
    df[numeric_col].notna().sum()
)

print("\nResearch results:")

print(
    df[
        [
            "common_name",
            "biomass_equation_candidate",
            "ipcc_carbon_fraction_candidate"
        ]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("Original v2 file unchanged.")
print("No biomass equation has been approved.")
print("No annual CO2 absorption has been calculated.")
