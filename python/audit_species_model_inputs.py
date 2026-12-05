
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "species_traits"

INPUT = (
    FOLDER / "species_trait_library_v3_model_candidates.csv"
)

OUTPUT = (
    FOLDER / "species_trait_library_v4_model_readiness.csv"
)

GAP_REPORT = (
    FOLDER / "species_missing_inputs_v0.csv"
)

# Load the previous library
df = pd.read_csv(INPUT, keep_default_na=False)

if len(df) != 10:
    raise ValueError("Expected 10 species/categories")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate species names")

woody = {"Rubber", "Teak", "Jackfruit", "Mango"}
managed = {"Cinnamon", "Gliricidia"}
palms = {"Coconut", "Arecanut"}
unresolved = {"Mahogany", "Tea shade trees"}

expected = woody | managed | palms | unresolved

if set(df["common_name"]) != expected:
    raise ValueError("Unexpected species/category names")

# Add research tracking fields
new_columns = [
    "field_measurements_required",
    "root_shoot_research_status",
    "growth_model_research_status",
    "annual_co2_model_readiness",
    "mentor_decision_required"
]

for col in new_columns:
    if col in df.columns:
        raise ValueError(f"Column already exists: {col}")
    df[col] = ""

gap_rows = []

# Check each species
for index, row in df.iterrows():

    name = row["common_name"]

    if name in woody:
        measurements = (
            "DBH_cm; total_height_m; tree_age_years; "
            "measurement_date; management_history"
        )
        decision = (
            "Validate applicability of Chave equation"
        )

    elif name in managed:
        measurements = (
            "Stem_count; stem_diameters_cm; "
            "height_m; age_years; pruning_history; "
            "measurement_date"
        )
        decision = (
            "Select management-specific biomass equation"
        )

    elif name in palms:
        measurements = (
            "Palm_age_years; height_m; "
            "species_appropriate_stem_measurements; "
            "measurement_date"
        )
        decision = (
            "Select and validate palm-specific model"
        )

    else:
        measurements = (
            "Exact_species_identity_required_first"
        )
        decision = (
            "Confirm exact species with mentor"
        )

    df.at[
        index, "field_measurements_required"
    ] = measurements

    df.at[
        index, "root_shoot_research_status"
    ] = "APPLICABLE_RATIO_NOT_APPROVED"

    df.at[
        index, "growth_model_research_status"
    ] = "GROWTH_CURVE_NOT_SELECTED_OR_CALIBRATED"

    df.at[
        index, "annual_co2_model_readiness"
    ] = "NOT_READY"

    df.at[
        index, "mentor_decision_required"
    ] = decision

    # Identify missing scientific fields
    research_fields = [
        "root_shoot_ratio",
        "growth_curve_A",
        "growth_curve_k",
        "growth_curve_p",
        "stomatal_density",
        "stomatal_pore_area"
    ]

    missing = [
        col for col in research_fields
        if str(row[col]).strip() == ""
    ]

    # Original carbon fraction is still
    # unapproved even where a candidate exists
    if str(row["carbon_fraction"]).strip() == "":
        missing.append("approved_carbon_fraction")

    if str(row["scientific_name"]).strip() == "":
        missing.append("confirmed_scientific_name")

    gap_rows.append({
        "common_name": name,
        "scientific_name": row["scientific_name"],
        "missing_research_fields": "; ".join(missing),
        "missing_field_count": len(missing),
        "field_measurements_required": measurements,
        "mentor_decision_required": decision,
        "model_status": "NOT_READY"
    })

# Save without overwriting previous outputs
for path in [OUTPUT, GAP_REPORT]:
    if path.exists():
        raise FileExistsError(
            f"Output already exists: {path}"
        )

gaps = pd.DataFrame(gap_rows)

df.to_csv(OUTPUT, index=False)
gaps.to_csv(GAP_REPORT, index=False)

print("=== DAY 5: MODEL INPUT GAP ANALYSIS ===")
print("Species/categories checked:", len(df))

print(
    "Species identities unresolved:",
    df["scientific_name"].eq("").sum()
)

print(
    "Models not yet ready:",
    df["annual_co2_model_readiness"]
    .eq("NOT_READY").sum()
)

print("\nMissing data summary:")
print(
    gaps[
        [
            "common_name",
            "missing_field_count",
            "model_status"
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(OUTPUT)
print(GAP_REPORT)

print("\nNo scientific values were guessed.")
print("Previous species libraries unchanged.")
