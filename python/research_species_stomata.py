
from pathlib import Path
import pandas as pd

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "species_traits"

INPUT = (
    FOLDER / "species_trait_library_v6_growth_research.csv"
)

EVIDENCE_OUTPUT = (
    FOLDER / "species_stomatal_evidence_v0.csv"
)

LIBRARY_OUTPUT = (
    FOLDER / "species_trait_library_v7_stomata_research.csv"
)

COCONUT_SOURCE = (
    "https://www.pakbs.org/pjbot/"
    "paper_details.php?id=2449"
)

RUBBER_SOURCE = (
    "https://doi.org/10.22302/ppk.wp.v45i1.1265"
)

# ==========================================
# 2. LOAD SPECIES LIBRARY
# ==========================================

df = pd.read_csv(
    INPUT, keep_default_na=False
)

if len(df) != 10:
    raise ValueError("Expected 10 species/categories")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate species entries")

print("=== DAY 5: STOMATAL TRAIT RESEARCH ===")
print("Species/categories:", len(df))

# ==========================================
# 3. RECORD SCIENTIFIC OBSERVATIONS
# ==========================================

evidence_data = [
    {
        "common_name": "Coconut",
        "scientific_name": "Cocos nucifera",
        "variety_or_clone": "Sri Lanka Green Dwarf",
        "stomatal_density_per_mm2": 215.18,
        "leaf_surface": "abaxial",
        "study_country": "Pakistan",
        "source_year": 2010,
        "source_url": COCONUT_SOURCE
    },
    {
        "common_name": "Coconut",
        "scientific_name": "Cocos nucifera",
        "variety_or_clone": "Ranthambly",
        "stomatal_density_per_mm2": 189.87,
        "leaf_surface": "abaxial",
        "study_country": "Pakistan",
        "source_year": 2010,
        "source_url": COCONUT_SOURCE
    },
    {
        "common_name": "Rubber",
        "scientific_name": "Hevea brasiliensis",
        "variety_or_clone": "RRIC 100",
        "stomatal_density_per_mm2": 231,
        "leaf_surface": "abaxial",
        "study_country": "Indonesia",
        "source_year": 2026,
        "source_url": RUBBER_SOURCE
    },
    {
        "common_name": "Rubber",
        "scientific_name": "Hevea brasiliensis",
        "variety_or_clone": "IRR 112",
        "stomatal_density_per_mm2": 198,
        "leaf_surface": "abaxial",
        "study_country": "Indonesia",
        "source_year": 2026,
        "source_url": RUBBER_SOURCE
    },
    {
        "common_name": "Rubber",
        "scientific_name": "Hevea brasiliensis",
        "variety_or_clone": "SE",
        "stomatal_density_per_mm2": 176,
        "leaf_surface": "abaxial",
        "study_country": "Indonesia",
        "source_year": 2026,
        "source_url": RUBBER_SOURCE
    },
    {
        "common_name": "Rubber",
        "scientific_name": "Hevea brasiliensis",
        "variety_or_clone": "PB 260",
        "stomatal_density_per_mm2": 175,
        "leaf_surface": "abaxial",
        "study_country": "Indonesia",
        "source_year": 2026,
        "source_url": RUBBER_SOURCE
    }
]

evidence = pd.DataFrame(evidence_data)

evidence["review_status"] = (
    "LITERATURE_EVIDENCE_NOT_MODEL_APPROVED"
)

evidence["stomatal_pore_area_um2"] = pd.NA

# ==========================================
# 4. VALIDATE SCIENTIFIC DATA
# ==========================================

if len(evidence) != 6:
    raise ValueError("Expected 6 observations")

if evidence.duplicated(
    ["scientific_name", "variety_or_clone"]
).any():
    raise ValueError("Duplicate variety/clone")

if not (
    evidence["stomatal_density_per_mm2"] > 0
).all():
    raise ValueError("Invalid stomatal density")

expected_species = {"Coconut", "Rubber"}

if set(evidence["common_name"]) != expected_species:
    raise ValueError("Unexpected research species")

# ==========================================
# 5. UPDATE SPECIES RESEARCH STATUS
# ==========================================

new_columns = [
    "stomatal_research_status",
    "stomatal_evidence_summary",
    "stomatal_evidence_source",
    "stomatal_model_approval"
]

for col in new_columns:
    if col in df.columns:
        raise ValueError(f"Column already exists: {col}")
    df[col] = ""

for index, row in df.iterrows():

    name = row["common_name"]

    if name == "Coconut":

        df.at[
            index, "stomatal_research_status"
        ] = "VARIETY_SPECIFIC_EVIDENCE_FOUND"

        df.at[
            index, "stomatal_evidence_summary"
        ] = "2 coconut variety observations"

        df.at[
            index, "stomatal_evidence_source"
        ] = COCONUT_SOURCE

    elif name == "Rubber":

        df.at[
            index, "stomatal_research_status"
        ] = "CLONE_SPECIFIC_EVIDENCE_FOUND"

        df.at[
            index, "stomatal_evidence_summary"
        ] = "4 rubber clone observations"

        df.at[
            index, "stomatal_evidence_source"
        ] = RUBBER_SOURCE

    elif name in ["Mahogany", "Tea shade trees"]:

        df.at[
            index, "stomatal_research_status"
        ] = "SPECIES_ID_REQUIRED"

    else:

        df.at[
            index, "stomatal_research_status"
        ] = "FURTHER_LITERATURE_RESEARCH_REQUIRED"

    df.at[
        index, "stomatal_model_approval"
    ] = "NOT_APPROVED"

# ==========================================
# 6. KEEP ORIGINAL TRAIT VALUES EMPTY
# ==========================================

for col in [
    "stomatal_density",
    "stomatal_pore_area"
]:
    if df[col].astype(str).str.strip().ne("").any():
        raise ValueError(
            f"Unexpected approved value in {col}"
        )

# ==========================================
# 7. SAVE FILES
# ==========================================

for path in [EVIDENCE_OUTPUT, LIBRARY_OUTPUT]:
    if path.exists():
        raise FileExistsError(
            f"Output already exists: {path}"
        )

evidence.to_csv(
    EVIDENCE_OUTPUT, index=False
)

df.to_csv(
    LIBRARY_OUTPUT, index=False
)

# ==========================================
# 8. DISPLAY RESULTS
# ==========================================

print("\n=== STOMATAL EVIDENCE ===")
print("Literature observations:", len(evidence))
print(
    "Species with literature evidence:",
    evidence["common_name"].nunique()
)

print("\nObservations:")
print(
    evidence[
        [
            "common_name",
            "variety_or_clone",
            "stomatal_density_per_mm2"
        ]
    ].to_string(index=False)
)

print("\n=== SPECIES LIBRARY v7 ===")
print("Species/categories:", len(df))

print(
    "With identified stomatal literature:",
    df["stomatal_research_status"]
    .str.contains("EVIDENCE_FOUND")
    .sum()
)

print(
    "Still needing literature or identification:",
    (~df["stomatal_research_status"]
     .str.contains("EVIDENCE_FOUND"))
    .sum()
)

print("\n=== FILES SAVED ===")
print(EVIDENCE_OUTPUT)
print(LIBRARY_OUTPUT)

print("\nNo universal stomatal values assigned.")
print("Stomatal pore areas remain unavailable.")
print("Previous species library unchanged.")
