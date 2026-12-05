"""Prepare auditable, unapproved Day 5 research candidates for later SQL import.

Run from the Carbon-Platform project root:
    python python/prepare_species_traits_seed.py
Does not connect to or change PostgreSQL.
"""
from pathlib import Path
import json
import math
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data" / "species_traits" / "species_trait_library_v8_evidence_review.csv"
OUTPUT = ROOT / "data" / "processed" / "day6_species_traits_seed_v0.csv"

# Numeric and text candidates remain separate; no inferred root-to-shoot
# or stomatal values are created from blank source fields.
TRAITS = [
    ("wood_density_g_cm3", "wood_density_g_cm3", "numeric", "g/cm3"),
    ("palm_stem_density_candidate_g_cm3", "palm_stem_density_candidate_g_cm3", "numeric", "g/cm3"),
    ("ipcc_carbon_fraction_candidate", "ipcc_carbon_fraction_candidate", "numeric", "fraction"),
    ("growth_model_equation", "growth_model_candidate_equation", "text", ""),
]

source = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
required = {"common_name", "scientific_name", *(item[0] for item in TRAITS)}
missing = sorted(required - set(source.columns))
if missing:
    raise ValueError(f"Missing columns in Day 5 CSV: {missing}")
if len(source) != 10:
    raise ValueError(f"Expected 10 species/categories, found {len(source)}")
if source["common_name"].str.strip().eq("").any():
    raise ValueError("Found a species/category with a missing common_name")
if source["common_name"].str.strip().str.casefold().duplicated().any():
    raise ValueError("Duplicate species/category names")
if OUTPUT.exists():
    raise FileExistsError(f"Output exists; inspect it before overwriting: {OUTPUT}")

rows = []
for index, record in source.iterrows():
    name = record["common_name"].strip()
    for source_column, trait_name, kind, unit in TRAITS:
        raw = record[source_column].strip()
        if not raw:
            continue

        numeric_value, text_value = "", ""
        if kind == "numeric":
            value = float(raw)
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"Invalid {source_column} for {name}: {raw}")
            if "density" in source_column and value > 2:
                raise ValueError(f"Unusual density for {name}: {raw} g/cm3; review source")
            if "carbon_fraction" in source_column and not 0 < value < 1:
                raise ValueError(f"Invalid carbon fraction for {name}: {raw}")
            numeric_value = str(value)
        else:
            text_value = raw

        # Keep the exact Day 5 source row for traceability. These references
        # are NOT assumed to prove that a candidate equation is species-valid.
        original_row = {
            str(key): str(value).strip()
            for key, value in record.items()
            if str(value).strip()
        }
        evidence = {
            "source_file": INPUT.name,
            "source_csv_row": int(index) + 2,
            "source_value_column": source_column,
            "evidence_status": "research_candidate_not_approved",
            "original_day5_row": original_row,
        }
        rows.append({
            "common_name": name,
            "trait_name": trait_name,
            "numeric_value": numeric_value,
            "text_value": text_value,
            "unit": unit,
            "evidence_context": json.dumps(evidence, ensure_ascii=False),
            "confidence": "unassessed",
            "review_status": "pending_mentor_approval",
            "notes": "Day 5 research candidate only; not approved for CO2 calculations.",
        })

seed = pd.DataFrame(rows, columns=[
    "common_name", "trait_name", "numeric_value", "text_value",
    "unit", "evidence_context", "confidence", "review_status", "notes"
])
if len(seed) != 18:
    raise ValueError(f"Expected 18 candidate trait records from inspection, found {len(seed)}")
if seed.duplicated(["common_name", "trait_name"]).any():
    raise ValueError("Duplicate species/trait combinations")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
seed.to_csv(OUTPUT, index=False)
print("=== DAY 6: SCIENTIFIC TRAIT SEED PREPARATION ===")
print("Species/categories in source:", len(source))
print("Candidate trait records prepared:", len(seed))
print("\nRecords by trait:")
print(seed.groupby("trait_name").size().to_string())
print("\nReview status:", seed["review_status"].unique().tolist())
print("\nSaved:", OUTPUT)
print("PostgreSQL database unchanged.")
