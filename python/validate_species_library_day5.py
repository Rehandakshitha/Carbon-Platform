
from pathlib import Path
import pandas as pd

# ==========================================
# 1. PROJECT FILES
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "data" / "species_traits"

INPUT = FOLDER / "species_trait_library_v7_stomata_research.csv"
EVIDENCE_INPUT = FOLDER / "species_stomatal_evidence_v0.csv"

LIBRARY_OUTPUT = (
    FOLDER / "species_trait_library_v8_evidence_review.csv"
)
AUDIT_OUTPUT = (
    FOLDER / "day5_species_quality_audit_v0.csv"
)
EVIDENCE_OUTPUT = (
    FOLDER / "species_stomatal_evidence_v1_source_review.csv"
)

df = pd.read_csv(INPUT, keep_default_na=False)
evidence = pd.read_csv(
    EVIDENCE_INPUT, keep_default_na=False
)

print("=== DAY 5: FINAL SPECIES DATA AUDIT ===")

# ==========================================
# 2. CHECK DATASET STRUCTURE
# ==========================================

if len(df) != 10:
    raise ValueError("Expected 10 species/categories")

if df["common_name"].duplicated().any():
    raise ValueError("Duplicate species entries")

if len(evidence) != 6:
    raise ValueError("Expected 6 stomatal observations")

required = [
    "scientific_name",
    "wood_density_g_cm3",
    "gwdd_basic_specific_gravity",
    "ipcc_carbon_fraction_candidate",
    "carbon_fraction",
    "root_shoot_ratio",
    "growth_curve_A",
    "growth_curve_k",
    "growth_curve_p",
    "stomatal_density",
    "stomatal_pore_area",
    "biomass_equation_candidate"
]

for column in required:
    if column not in df.columns:
        raise ValueError(f"Missing column: {column}")

# ==========================================
# 3. VERIFY LITERATURE OBSERVATIONS
# ==========================================

# Values checked against the two
# published article abstracts.

expected_values = {
    ("Coconut", "Sri Lanka Green Dwarf"): 215.18,
    ("Coconut", "Ranthambly"): 189.87,
    ("Rubber", "RRIC 100"): 231.00,
    ("Rubber", "IRR 112"): 198.00,
    ("Rubber", "SE"): 176.00,
    ("Rubber", "PB 260"): 175.00
}

actual_keys = set()

for _, row in evidence.iterrows():

    key = (
        row["common_name"],
        row["variety_or_clone"]
    )

    if key in actual_keys:
        raise ValueError(f"Duplicate evidence: {key}")

    actual_keys.add(key)

    if key not in expected_values:
        raise ValueError(f"Unexpected evidence: {key}")

    measured = float(row["stomatal_density_per_mm2"])

    if abs(measured - expected_values[key]) > 0.001:
        raise ValueError(f"Literature mismatch: {key}")

if actual_keys != set(expected_values):
    raise ValueError("Incomplete stomatal evidence")

publisher_urls = {
    "Coconut": (
        "https://www.pakbs.org/pjbot/"
        "paper_details.php?id=2449"
    ),
    "Rubber": (
        "https://ejournal.puslitkaret.co.id/"
        "index.php/wartaperkaretan/article/view/1265"
    )
}

evidence["verified_publisher_url"] = (
    evidence["common_name"].map(publisher_urls)
)

evidence["source_review_status"] = (
    "PUBLISHED_ABSTRACT_VALUES_MATCH"
)

evidence["model_use_status"] = (
    "NOT_APPROVED_AS_SPECIES_WIDE_PARAMETER"
)

# ==========================================
# 4. CHECK MISSING PRIMARY MODEL VALUES
# ==========================================

def is_missing(value):
    return str(value).strip().lower() in {
        "", "nan", "none", "<na>", "null"
    }

primary_fields = [
    "carbon_fraction",
    "root_shoot_ratio",
    "growth_curve_A",
    "growth_curve_k",
    "growth_curve_p",
    "stomatal_density",
    "stomatal_pore_area"
]

# They should still be empty because
# no species-wide values are approved.
for field in primary_fields:

    if not df[field].map(is_missing).all():
        raise ValueError(
            f"Unreviewed approved value in {field}"
        )

# ==========================================
# 5. AUDIT EACH TREE CATEGORY
# ==========================================

counts = (
    evidence.groupby("common_name")
    .size()
    .to_dict()
)

audit_rows = []

for _, row in df.iterrows():

    name = row["common_name"]

    identity_confirmed = not is_missing(
        row["scientific_name"]
    )

    density_found = not is_missing(
        row["gwdd_basic_specific_gravity"]
    )

    carbon_candidate_found = not is_missing(
        row["ipcc_carbon_fraction_candidate"]
    )

    observation_count = counts.get(name, 0)

    missing = [
        field for field in primary_fields
        if is_missing(row[field])
    ]

    if not identity_confirmed:
        priority = "CONFIRM_EXACT_SPECIES"

    elif name in {"Coconut", "Arecanut"}:
        priority = "VALIDATE_PALM_SPECIFIC_MODELS"

    elif name in {"Cinnamon", "Gliricidia"}:
        priority = "VALIDATE_MANAGEMENT_SPECIFIC_MODELS"

    else:
        priority = "REVIEW_BIOMASS_AND_GROWTH_MODELS"

    audit_rows.append({
        "common_name": name,
        "scientific_name": row["scientific_name"],
        "identity_confirmed": identity_confirmed,
        "gwdd_density_evidence_available": density_found,
        "ipcc_carbon_candidate_available":
            carbon_candidate_found,
        "stomatal_literature_observations":
            observation_count,
        "missing_primary_trait_count": len(missing),
        "missing_primary_traits": "; ".join(missing),
        "research_priority": priority,
        "model_readiness": "NOT_READY",
        "mentor_signoff": "PENDING"
    })

audit = pd.DataFrame(audit_rows)

# ==========================================
# 6. UPDATE LIBRARY REVIEW STATUS
# ==========================================

audit_lookup = audit.set_index("common_name")

df["stomatal_literature_observation_count"] = (
    df["common_name"].map(counts).fillna(0).astype(int)
)

df["final_day5_review_status"] = (
    "PROVISIONAL_PENDING_MENTOR"
)

df["mentor_research_priority"] = (
    df["common_name"].map(
        audit_lookup["research_priority"]
    )
)

df["model_approval_status"] = "NOT_APPROVED"

# ==========================================
# 7. SAVE VALIDATED OUTPUTS
# ==========================================

for path in [
    LIBRARY_OUTPUT,
    AUDIT_OUTPUT,
    EVIDENCE_OUTPUT
]:
    if path.exists():
        raise FileExistsError(
            f"Output already exists: {path}"
        )

df.to_csv(LIBRARY_OUTPUT, index=False)
audit.to_csv(AUDIT_OUTPUT, index=False)
evidence.to_csv(EVIDENCE_OUTPUT, index=False)

# ==========================================
# 8. FINAL REPORT
# ==========================================

print("Species/categories:", len(df))
print("Verified literature observations:", len(evidence))

print(
    "Identities unresolved:",
    (~audit["identity_confirmed"]).sum()
)

print(
    "GWDD matches:",
    audit["gwdd_density_evidence_available"].sum()
)

print(
    "Categories with stomatal evidence:",
    (audit["stomatal_literature_observations"] > 0).sum()
)

print(
    "Models awaiting approval:",
    audit["model_readiness"].eq("NOT_READY").sum()
)

print("\n=== SPECIES QUALITY REPORT ===")

print(
    audit[
        [
            "common_name",
            "stomatal_literature_observations",
            "missing_primary_trait_count",
            "research_priority"
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(LIBRARY_OUTPUT)
print(AUDIT_OUTPUT)
print(EVIDENCE_OUTPUT)

print("\nPrevious datasets unchanged.")
print("No unsupported scientific values inserted.")
print("Day 5 remains provisional pending mentor review.")
