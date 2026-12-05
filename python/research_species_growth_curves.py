
from pathlib import Path
import pandas as pd

# 1. Project file locations
ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "species_traits"

INPUT = (
    FOLDER /
    "species_trait_library_v5_root_shoot_research.csv"
)

OUTPUT = (
    FOLDER /
    "species_trait_library_v6_growth_research.csv"
)

# 2. Scientific reference
GROWTH_SOURCE = (
    "https://doi.org/10.1038/s41467-022-31380-7"
)

GROWTH_EQUATION = "B(t) = A * (1 - exp(-k*t))^p"

# 3. Load existing species data
df = pd.read_csv(
    INPUT, keep_default_na=False
)

if len(df) != 10:
    raise ValueError("Expected 10 species/categories")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate species names")

print("=== DAY 5: GROWTH CURVE RESEARCH ===")
print("Species/categories:", len(df))

# 4. Species groups
woody = {
    "Rubber", "Teak", "Jackfruit", "Mango"
}

managed = {
    "Cinnamon", "Gliricidia"
}

palms = {
    "Coconut", "Arecanut"
}

unresolved = {
    "Mahogany", "Tea shade trees"
}

if set(df["common_name"]) != (
    woody | managed | palms | unresolved
):
    raise ValueError("Unexpected species/category")

# 5. Add research columns
new_columns = [
    "growth_model_candidate",
    "growth_model_equation",
    "growth_model_source",
    "growth_model_target",
    "growth_model_required_data",
    "growth_model_review_note"
]

for col in new_columns:
    if col in df.columns:
        raise ValueError(f"Column exists: {col}")
    df[col] = ""

# 6. Record modelling options
for index, row in df.iterrows():

    name = row["common_name"]

    if name in woody:

        df.at[
            index, "growth_model_candidate"
        ] = "CHAPMAN_RICHARDS_EVALUATE"

        df.at[
            index, "growth_model_equation"
        ] = GROWTH_EQUATION

        df.at[
            index, "growth_model_source"
        ] = GROWTH_SOURCE

        df.at[
            index, "growth_model_target"
        ] = "Aboveground biomass over time"

        df.at[
            index, "growth_model_required_data"
        ] = (
            "Tree or stand age; repeated biomass "
            "observations; site conditions"
        )

        df.at[
            index, "growth_model_review_note"
        ] = (
            "Published reference concerns forest "
            "stands. Check applicability to "
            "individual trees or plantations."
        )

        status = "GROWTH_MODEL_REQUIRES_CALIBRATION"

    elif name in managed:

        df.at[
            index, "growth_model_candidate"
        ] = "MANAGEMENT_SPECIFIC_GROWTH_REVIEW"

        df.at[
            index, "growth_model_required_data"
        ] = (
            "Age; pruning/coppicing history; "
            "repeated biomass measurements"
        )

        df.at[
            index, "growth_model_review_note"
        ] = (
            "Management may alter the growth "
            "pattern and biomass accumulation."
        )

        status = "MANAGEMENT_MODEL_RESEARCH_REQUIRED"

    elif name in palms:

        df.at[
            index, "growth_model_candidate"
        ] = "PALM_SPECIFIC_GROWTH_REVIEW"

        df.at[
            index, "growth_model_required_data"
        ] = (
            "Palm age; repeated biomass or "
            "validated growth measurements"
        )

        df.at[
            index, "growth_model_review_note"
        ] = (
            "Investigate palm-specific growth "
            "and biomass research."
        )

        status = "PALM_GROWTH_RESEARCH_REQUIRED"

    else:

        df.at[
            index, "growth_model_candidate"
        ] = "SPECIES_ID_REQUIRED"

        df.at[
            index, "growth_model_required_data"
        ] = "Confirmed scientific identity"

        df.at[
            index, "growth_model_review_note"
        ] = "Confirm species before model selection."

        status = "SPECIES_ID_REQUIRED"

    df.at[
        index, "growth_model_research_status"
    ] = status

# 7. Preserve missing growth parameters
for col in [
    "growth_curve_A",
    "growth_curve_k",
    "growth_curve_p"
]:
    if df[col].astype(str).str.strip().ne("").any():
        raise ValueError(
            f"Unexpected existing growth value: {col}"
        )

# 8. Save new version
if OUTPUT.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT}"
    )

df.to_csv(OUTPUT, index=False)

# 9. Show results
print("\n=== GROWTH RESEARCH RESULTS ===")

print("Woody-tree model candidates:", len(woody))
print("Management-specific reviews:", len(managed))
print("Palm-specific reviews:", len(palms))
print("Unresolved identities:", len(unresolved))

print(
    df[
        [
            "common_name",
            "growth_model_candidate",
            "growth_model_research_status"
        ]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("Growth parameters A, k and p remain empty.")
print("No species growth model has been calibrated.")
print("Previous library v5 unchanged.")
