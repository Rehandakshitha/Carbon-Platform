
from pathlib import Path
import pandas as pd

# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

DISTRICT_FILE = (
    ROOT / "data" / "districts" /
    "district_master_v7_climatology_provisional.csv"
)

SPECIES_FILE = (
    ROOT / "data" / "species_traits" /
    "species_trait_library_v8_evidence_review.csv"
)

OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DISTRICT_OUTPUT = (
    OUTPUT_DIR / "day6_districts_seed_v0.csv"
)

SPECIES_OUTPUT = (
    OUTPUT_DIR / "day6_species_seed_v0.csv"
)

# ==========================================
# 2. LOAD EXISTING DATA
# ==========================================

districts = pd.read_csv(
    DISTRICT_FILE, keep_default_na=False
)

species = pd.read_csv(
    SPECIES_FILE, keep_default_na=False
)

print("=== DAY 6: DATABASE SEED PREPARATION ===")

print("District records:", len(districts))
print("Species/categories:", len(species))

# ==========================================
# 3. VALIDATE AND PREPARE DISTRICTS
# ==========================================

if len(districts) != 25:
    raise ValueError("Expected 25 districts")

required_district_columns = [
    "district_name",
    "province"
]

for col in required_district_columns:
    if col not in districts.columns:
        raise ValueError(f"Missing district column: {col}")

district_seed = districts[
    required_district_columns
].copy()

district_seed["district_name"] = (
    district_seed["district_name"]
    .astype(str)
    .str.strip()
    .replace({"Moneragala": "Monaragala"})
)

district_seed["province"] = (
    district_seed["province"]
    .astype(str)
    .str.strip()
)

if district_seed["district_name"].eq("").any():
    raise ValueError("Missing district names")

if district_seed["province"].eq("").any():
    raise ValueError("Missing provinces")

if (
    district_seed["district_name"]
    .str.casefold()
    .duplicated()
    .any()
):
    raise ValueError("Duplicate districts")

# GIS information remains provisional.
district_seed["boundary_review_status"] = (
    "provisional"
)

# ==========================================
# 4. VALIDATE AND PREPARE SPECIES
# ==========================================

if len(species) != 10:
    raise ValueError("Expected 10 species/categories")

required_species_columns = [
    "common_name",
    "scientific_name",
    "biomass_equation_candidate"
]

for col in required_species_columns:
    if col not in species.columns:
        raise ValueError(f"Missing species column: {col}")

species_seed = species[
    required_species_columns
].copy()

species_seed["common_name"] = (
    species_seed["common_name"]
    .astype(str)
    .str.strip()
)

species_seed["scientific_name"] = (
    species_seed["scientific_name"]
    .astype(str)
    .str.strip()
)

species_seed["biomass_equation_candidate"] = (
    species_seed["biomass_equation_candidate"]
    .astype(str)
    .str.strip()
)

if species_seed["common_name"].eq("").any():
    raise ValueError("Missing common names")

if (
    species_seed["common_name"]
    .str.casefold()
    .duplicated()
    .any()
):
    raise ValueError("Duplicate species")

# Rename the candidate field for the
# database's equation_class column.
species_seed = species_seed.rename(
    columns={
        "biomass_equation_candidate":
            "equation_class"
    }
)

# Mark scientific identities as provisional.
species_seed["identity_status"] = (
    species_seed["scientific_name"].apply(
        lambda name: (
            "sourced_pending_approval"
            if name else "pending_confirmation"
        )
    )
)

species_seed["notes"] = (
    "Provisional Day 5 research. "
    "Equation is a candidate, not approved."
)

# ==========================================
# 5. CONFIRM OUTPUT COLUMN ORDER
# ==========================================

district_seed = district_seed[
    [
        "district_name",
        "province",
        "boundary_review_status"
    ]
]

species_seed = species_seed[
    [
        "common_name",
        "scientific_name",
        "equation_class",
        "identity_status",
        "notes"
    ]
]

# ==========================================
# 6. SAVE DATABASE-READY FILES
# ==========================================

for path in [DISTRICT_OUTPUT, SPECIES_OUTPUT]:
    if path.exists():
        raise FileExistsError(
            f"Output already exists: {path}"
        )

district_seed.to_csv(
    DISTRICT_OUTPUT, index=False
)

species_seed.to_csv(
    SPECIES_OUTPUT, index=False
)

# ==========================================
# 7. DISPLAY RESULTS
# ==========================================

print("\n=== DISTRICT SEED DATA ===")
print("Records:", len(district_seed))

print(
    district_seed.head(5).to_string(index=False)
)

print("\n=== SPECIES SEED DATA ===")
print("Records:", len(species_seed))

print(
    species_seed[
        [
            "common_name",
            "scientific_name",
            "identity_status"
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(DISTRICT_OUTPUT)
print(SPECIES_OUTPUT)

print("\nDatabase unchanged.")
print("Data prepared for import.")
