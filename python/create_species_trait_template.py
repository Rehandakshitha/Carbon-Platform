
from pathlib import Path
import pandas as pd

# STEP 1: Identify our project folder
ROOT = Path(__file__).resolve().parent.parent

# STEP 2: Choose where to save the dataset
OUTPUT = ROOT / "data" / "species_traits"
OUTPUT.mkdir(parents=True, exist_ok=True)

FILE = OUTPUT / "species_trait_library_v0.csv"

# STEP 3: Define the 10 priority species/categories
species = [
    "Coconut",
    "Rubber",
    "Teak",
    "Mahogany",
    "Jackfruit",
    "Mango",
    "Cinnamon",
    "Gliricidia",
    "Tea shade trees",
    "Arecanut"
]

# STEP 4: Define the characteristics to research
columns = [
    "common_name",
    "scientific_name",
    "equation_class",
    "wood_density_g_cm3",
    "carbon_fraction",
    "root_shoot_ratio",
    "growth_curve_A",
    "growth_curve_k",
    "growth_curve_p",
    "stomatal_density",
    "stomatal_pore_area",
    "source_name",
    "source_url",
    "source_year",
    "confidence_level",
    "review_status",
    "notes"
]

# STEP 5: Create one empty record per species
rows = []

for name in species:
    row = {column: "" for column in columns}
    row["common_name"] = name
    row["review_status"] = "PENDING_RESEARCH"
    rows.append(row)

# STEP 6: Convert the records into a DataFrame
df = pd.DataFrame(rows, columns=columns)

# STEP 7: Save the dataset without overwriting
# an existing library
if FILE.exists():
    print("Template already exists:", FILE)
    print("Existing data was not overwritten.")
else:
    df.to_csv(FILE, index=False)
    print("=== SPECIES TRAIT LIBRARY ===")
    print("Species/categories:", len(df))
    print("Columns:", len(df.columns))
    print("Status: PENDING_RESEARCH")
    print("Saved:", FILE)
