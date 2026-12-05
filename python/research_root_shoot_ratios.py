
from pathlib import Path
import pandas as pd

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

FOLDER = ROOT / "data" / "species_traits"

INPUT = (
    FOLDER /
    "species_trait_library_v4_model_readiness.csv"
)

REFERENCE_OUTPUT = (
    FOLDER /
    "ipcc2019_tropical_asia_root_shoot_reference_v0.csv"
)

LIBRARY_OUTPUT = (
    FOLDER /
    "species_trait_library_v5_root_shoot_research.csv"
)

SOURCE_URL = (
    "https://www.ipcc-nggip.iges.or.jp/public/"
    "2019rf/pdf/4_Volume4/"
    "19R_V4_Ch04_Forest%20Land.pdf"
)

# ==========================================
# 2. LOAD OUR EXISTING LIBRARY
# ==========================================

df = pd.read_csv(
    INPUT, keep_default_na=False
)

if len(df) != 10:
    raise ValueError("Expected 10 species/categories")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate species")

print("=== DAY 5: ROOT-TO-SHOOT RESEARCH ===")
print("Species/categories:", len(df))

# ==========================================
# 3. IPCC 2019 TABLE 4.4 REFERENCE VALUES
# ==========================================

# Format:
# Ecological zone, forest origin,
# AGB density class, root-to-shoot ratio,
# uncertainty description.
#
# All entries below refer to tropical Asia.

reference_data = [
    ("Tropical Rainforest", "Natural",
     "<=125", 0.207, "SD 0.072"),

    ("Tropical Rainforest", "Planted",
     "<=125", 0.325, "SD 0.025"),

    ("Tropical Rainforest", "Natural",
     ">125", 0.212, "SD 0.077"),

    ("Tropical Moist", "Natural",
     "<=125", 0.323, "SD 0.073"),

    ("Tropical Moist", "Natural",
     ">125", 0.246, "SD 0.036"),

    ("Tropical Dry", "Natural",
     "<=125", 0.440, "Default +/-90%"),

    ("Tropical Dry", "Natural",
     ">125", 0.379, "SD 0.040"),

    ("Tropical Mountain", "Natural",
     "<=125", 0.322, "SD 0.084"),

    ("Tropical Mountain", "Natural",
     ">125", 0.345, "SD 0.280")
]

reference_rows = []

for zone, origin, agb_class, ratio, uncertainty in reference_data:

    reference_rows.append({
        "continent": "Asia",
        "domain": "Tropical",
        "ecological_zone": zone,
        "forest_origin": origin,
        "agb_density_class_tonnes_ha": agb_class,
        "root_shoot_ratio": ratio,
        "uncertainty_description": uncertainty,
        "source": "IPCC 2019 Refinement",
        "source_table": "Volume 4 Chapter 4 Table 4.4",
        "source_page": "4.18",
        "source_url": SOURCE_URL,
        "applicability_status": "CONTEXT_MATCH_REQUIRED"
    })

reference = pd.DataFrame(reference_rows)

# ==========================================
# 4. VALIDATE SCIENTIFIC REFERENCE DATA
# ==========================================

if len(reference) != 9:
    raise ValueError("Expected 9 reference records")

if not reference["root_shoot_ratio"].between(
    0, 1
).all():
    raise ValueError("Invalid ratio values")

keys = [
    "ecological_zone",
    "forest_origin",
    "agb_density_class_tonnes_ha"
]

if reference.duplicated(keys).any():
    raise ValueError("Duplicate IPCC categories")

# ==========================================
# 5. LINK RESEARCH TO THE SPECIES LIBRARY
# ==========================================

new_columns = [
    "root_shoot_candidate_source",
    "root_shoot_context_required",
    "root_shoot_assignment_status"
]

for col in new_columns:
    if col in df.columns:
        raise ValueError(f"Column already exists: {col}")
    df[col] = ""

woody = {
    "Rubber", "Teak", "Jackfruit",
    "Mango", "Cinnamon", "Gliricidia"
}

palms = {"Coconut", "Arecanut"}

unresolved = {
    "Mahogany", "Tea shade trees"
}

for index, row in df.iterrows():

    name = row["common_name"]

    df.at[
        index, "root_shoot_candidate_source"
    ] = SOURCE_URL

    if name in woody:

        df.at[
            index, "root_shoot_context_required"
        ] = (
            "Ecological zone; forest origin; "
            "AGB tonnes/ha; land-use applicability"
        )

        df.at[
            index, "root_shoot_assignment_status"
        ] = "IPCC_CONTEXT_REVIEW_REQUIRED"

    elif name in palms:

        df.at[
            index, "root_shoot_context_required"
        ] = (
            "Palm-specific root biomass evidence"
        )

        df.at[
            index, "root_shoot_assignment_status"
        ] = "PALM_SPECIFIC_RESEARCH_REQUIRED"

    elif name in unresolved:

        df.at[
            index, "root_shoot_context_required"
        ] = "Confirmed species identity"

        df.at[
            index, "root_shoot_assignment_status"
        ] = "SPECIES_ID_REQUIRED"

# ==========================================
# 6. SAVE WITHOUT OVERWRITING
# ==========================================

for path in [REFERENCE_OUTPUT, LIBRARY_OUTPUT]:
    if path.exists():
        raise FileExistsError(
            f"Output already exists: {path}"
        )

reference.to_csv(
    REFERENCE_OUTPUT, index=False
)

df.to_csv(
    LIBRARY_OUTPUT, index=False
)

# ==========================================
# 7. DISPLAY RESULTS
# ==========================================

print("\n=== IPCC REFERENCE DATA ===")
print("Reference categories:", len(reference))
print("Source: IPCC 2019 Table 4.4")

print("\n=== SPECIES REVIEW ===")

print(
    df[
        [
            "common_name",
            "root_shoot_assignment_status"
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(REFERENCE_OUTPUT)
print(LIBRARY_OUTPUT)

print("\nNo root-to-shoot ratios assigned to species.")
print("Original root_shoot_ratio column unchanged.")
print("Previous libraries unchanged.")
