
from pathlib import Path
import pandas as pd
import requests

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

SPECIES_DIR = ROOT / "data" / "species_traits"
RAW_DIR = ROOT / "data" / "raw" / "wood_density"

RAW_DIR.mkdir(parents=True, exist_ok=True)

INPUT = (
    SPECIES_DIR / "species_trait_library_v1_identity.csv"
)

RAW_FILE = (
    RAW_DIR / "gwddagg_v2.2_binomial.csv"
)

OUTPUT = (
    SPECIES_DIR /
    "species_trait_library_v2_wood_density_candidates.csv"
)

SOURCE_URL = (
    "https://zenodo.org/records/20815517/files/"
    "gwddagg_v2.2_binomial.csv?download=1"
)

REFERENCE_URL = (
    "https://doi.org/10.5281/zenodo.20815517"
)

# ==========================================
# 2. LOAD EXISTING SPECIES LIBRARY
# ==========================================

species = pd.read_csv(
    INPUT, keep_default_na=False
)

if len(species) != 10:
    raise ValueError("Expected 10 species/categories")

if species["common_name"].duplicated().any():
    raise ValueError("Duplicate species entries")

print("=== DAY 5: WOOD DENSITY RESEARCH ===")
print("Species/categories:", len(species))

# ==========================================
# 3. DOWNLOAD SCIENTIFIC DATA
# ==========================================

if not RAW_FILE.exists():

    print("Downloading GWDD v2.2...")

    response = requests.get(
        SOURCE_URL,
        timeout=120
    )

    response.raise_for_status()

    RAW_FILE.write_bytes(response.content)

else:
    print("Using downloaded GWDD dataset")

# ==========================================
# 4. READ AND VALIDATE DATABASE
# ==========================================

wood = pd.read_csv(RAW_FILE)

required = [
    "binomial",
    "wsg_est",
    "nb",
    "nb_sources"
]

missing = [
    col for col in required
    if col not in wood.columns
]

if missing:
    raise ValueError(
        f"Missing database columns: {missing}"
    )

if wood["binomial"].duplicated().any():
    raise ValueError(
        "Duplicate binomial names in source"
    )

print("Database species:", len(wood))


# ==========================================
# 5. CREATE RESEARCH COLUMNS - CORRECTED
# ==========================================

# Numeric columns store measurements and counts
numeric_columns = {
    "gwdd_basic_specific_gravity": "Float64",
    "gwdd_record_count": "Int64",
    "gwdd_source_count": "Int64",
    "palm_stem_density_candidate_g_cm3": "Float64"
}

# Text columns store URLs and review labels
text_columns = [
    "gwdd_reference_url",
    "wood_density_review_status",
    "biomass_equation_candidate"
]

# Create numeric columns with correct data types
for col, dtype in numeric_columns.items():

    if col in species.columns:
        raise ValueError(
            f"Column already exists: {col}"
        )

    species[col] = pd.Series(
        pd.NA,
        index=species.index,
        dtype=dtype
    )

# Create text columns
for col in text_columns:

    if col in species.columns:
        raise ValueError(
            f"Column already exists: {col}"
        )

    species[col] = ""

# Convert the original wood density column
# from the species template into numeric format
species["wood_density_g_cm3"] = (
    pd.to_numeric(
        species["wood_density_g_cm3"].replace(
            "", pd.NA
        ),
        errors="raise"
    ).astype("Float64")
)

print("Research columns created successfully.")
print("Numeric data types configured correctly.")


# ==========================================
# 6. MATCH USING SCIENTIFIC NAMES
# ==========================================

matched = 0
palm_count = 0

palms = {"Coconut", "Arecanut"}

for index, row in species.iterrows():

    common_name = row["common_name"]
    scientific_name = row["scientific_name"].strip()

    if not scientific_name:
        species.at[
            index, "wood_density_review_status"
        ] = "SPECIES_ID_REQUIRED"

        species.at[
            index, "biomass_equation_candidate"
        ] = "SPECIES_ID_REQUIRED"

        continue

    matches = wood.loc[
        wood["binomial"] == scientific_name
    ]

    if len(matches) != 1:
        species.at[
            index, "wood_density_review_status"
        ] = "NO_EXACT_DATABASE_MATCH"
        continue

    record = matches.iloc[0]

    density = float(record["wsg_est"])
    n_records = int(record["nb"])
    n_sources = int(record["nb_sources"])

    if not 0 < density < 1.5:
        raise ValueError(
            f"Invalid density: {scientific_name}"
        )

    if n_records < 1 or n_sources < 1:
        raise ValueError(
            f"Invalid evidence count: {scientific_name}"
        )

    species.at[
        index, "gwdd_basic_specific_gravity"
    ] = round(density, 3)

    species.at[
        index, "gwdd_record_count"
    ] = n_records

    species.at[
        index, "gwdd_source_count"
    ] = n_sources

    species.at[
        index, "gwdd_reference_url"
    ] = REFERENCE_URL

    matched += 1

    if common_name in palms:

        # Palms do not have ordinary woody
        # stems. Keep their density estimate
        # separate pending scientific review.

        species.at[
            index, "palm_stem_density_candidate_g_cm3"
        ] = round(density, 3)

        species.at[
            index, "wood_density_review_status"
        ] = "PALM_DENSITY_REVIEW_REQUIRED"

        species.at[
            index, "biomass_equation_candidate"
        ] = "PALM_SPECIFIC_MODEL_REQUIRED"

        palm_count += 1

    else:

        species.at[
            index, "wood_density_g_cm3"
        ] = round(density, 3)

        species.at[
            index, "wood_density_review_status"
        ] = "SOURCED_PENDING_APPROVAL"

        if common_name in [
            "Cinnamon",
            "Gliricidia"
        ]:

            species.at[
                index, "biomass_equation_candidate"
            ] = "MANAGEMENT_SPECIFIC_REVIEW"

        else:

            species.at[
                index, "biomass_equation_candidate"
            ] = "CHAVE_2014_EVALUATE"

# ==========================================
# 7. FINAL VALIDATION
# ==========================================

if matched != 8:
    raise ValueError(
        f"Expected 8 exact matches, found {matched}"
    )

if palm_count != 2:
    raise ValueError("Expected 2 palm records")

if OUTPUT.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT}"
    )

# ==========================================
# 8. SAVE NEW LIBRARY
# ==========================================

species.to_csv(
    OUTPUT, index=False
)

# ==========================================
# 9. DISPLAY RESULTS
# ==========================================

print("\n=== WOOD DENSITY RESULTS ===")

print("Species matched:", matched)
print("Palms requiring separate review:", palm_count)
print(
    "Species identities unresolved:",
    species["scientific_name"].eq("").sum()
)

print(
    species[
        [
            "common_name",
            "scientific_name",
            "gwdd_basic_specific_gravity",
            "wood_density_review_status"
        ]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("Original v1 file unchanged.")
print("All biomass equations await review.")
