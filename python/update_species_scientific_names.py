
from pathlib import Path
import pandas as pd

# 1. Project locations
ROOT = Path(__file__).resolve().parent.parent

FOLDER = ROOT / "data" / "species_traits"

INPUT = FOLDER / "species_trait_library_v0.csv"
OUTPUT = FOLDER / "species_trait_library_v1_identity.csv"

# 2. Scientific name research
# Each URL supports the species identification.

species_data = {
    "Coconut": (
        "Cocos nucifera",
        "Open University of Sri Lanka",
        "https://ou.ac.lk/cessd/ousl-sustainability/native-plants-conservation/"
    ),
    "Rubber": (
        "Hevea brasiliensis",
        "National Building Research Organisation",
        "https://www.nbro.gov.lk/images/special_projects/Nature_based/Plant-manual-FINAL---Attachment-ii.pdf"
    ),
    "Teak": (
        "Tectona grandis",
        "Sri Lanka woody perennial plant checklist",
        "https://e-thaksalawa.moe.gov.lk/content/library_repository/pdf/nsf/divi-632/checklist_of_woody_perennial_plants_632_na_15.pdf"
    ),
    "Jackfruit": (
        "Artocarpus heterophyllus",
        "Open University of Sri Lanka",
        "https://ou.ac.lk/cessd/ousl-sustainability/native-plants-conservation/"
    ),
    "Mango": (
        "Mangifera indica",
        "Open University of Sri Lanka",
        "https://ou.ac.lk/cessd/ousl-sustainability/native-plants-conservation/"
    ),
    "Cinnamon": (
        "Cinnamomum verum",
        "Department of Agriculture Sri Lanka",
        "https://doa.gov.lk/crop-wild-relatives-project/"
    ),
    "Gliricidia": (
        "Gliricidia sepium",
        "Rajarata University Tree Inventory",
        "https://arboretum.rjt.ac.lk/tree-list/"
    ),
    "Arecanut": (
        "Areca catechu",
        "Open University of Sri Lanka",
        "https://ou.ac.lk/cessd/ousl-sustainability/native-plants-conservation/"
    )
}

# 3. Load original library
df = pd.read_csv(INPUT, keep_default_na=False)

print("=== SCIENTIFIC NAME RESEARCH ===")
print("Records loaded:", len(df))

# 4. Check names
expected_names = set(species_data) | {
    "Mahogany", "Tea shade trees"
}

if len(df) != 10:
    raise ValueError("Expected 10 records")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate common names")

if set(df["common_name"]) != expected_names:
    raise ValueError("Species names do not match template")

# 5. Update scientific names
for index, row in df.iterrows():

    name = row["common_name"]

    if name in species_data:

        scientific, source, url = species_data[name]

        df.at[index, "scientific_name"] = scientific
        df.at[index, "source_name"] = source
        df.at[index, "source_url"] = url

        df.at[index, "review_status"] = (
            "SCIENTIFIC_NAME_SOURCED"
        )

    elif name == "Mahogany":

        df.at[index, "review_status"] = (
            "MENTOR_CONFIRMATION_REQUIRED"
        )

        df.at[index, "notes"] = (
            "Confirm exact mahogany species before "
            "assigning biomass or wood density traits."
        )

    elif name == "Tea shade trees":

        df.at[index, "review_status"] = (
            "MENTOR_CONFIRMATION_REQUIRED"
        )

        df.at[index, "notes"] = (
            "Category includes multiple species. "
            "Confirm individual shade tree species."
        )

# 6. Do not overwrite existing output
if OUTPUT.exists():
    raise FileExistsError(
        f"Output already exists: {OUTPUT}"
    )

# 7. Save updated library
df.to_csv(OUTPUT, index=False)

# 8. Display results
print("\n=== UPDATED SPECIES LIBRARY ===")

print("Species/categories:", len(df))

print(
    "Scientific names sourced:",
    (df["review_status"] ==
     "SCIENTIFIC_NAME_SOURCED").sum()
)

print(
    "Mentor confirmation required:",
    (df["review_status"] ==
     "MENTOR_CONFIRMATION_REQUIRED").sum()
)

print(
    "\n",
    df[
        ["common_name", "scientific_name", "review_status"]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT)
print("Original v0 file unchanged.")
print("Scientific trait measurements still pending.")
