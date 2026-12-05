
from pathlib import Path
import pandas as pd

# =====================================
# 1. PROJECT PATHS
# =====================================

ROOT = Path(__file__).resolve().parent.parent

PROCESSED = ROOT / "data" / "processed"
DISTRICTS = ROOT / "data" / "districts"

CANDIDATE_FILE = (
    PROCESSED / "district_tree_crop_candidates_v0.csv"
)

MASTER_FILE = (
    DISTRICTS / "district_master_v5_soil_provisional.csv"
)

OUTPUT_FILE = (
    PROCESSED / "district_crop_extent_2014_dcs_v0.csv"
)

REVIEW_FILE = (
    PROCESSED / "district_crop_comparison_review_v0.csv"
)

SOURCE_URL = (
    "https://www.statistics.gov.lk/"
    "abstract2025/CHAP5/5.2.pdf"
)

# =====================================
# 2. OFFICIAL 2014 CENSUS DATA
# =====================================

# Table 5.2, DCS Statistical Abstract 2025
# Values are cultivated hectares in 2014.
# None represents unreported data, NOT zero.
#
# Format:
# District: (Tea, Rubber, Coconut)

crop_data = {
    "Colombo": (523, 6467, 8801),
    "Gampaha": (211, 3289, 54047),
    "Kalutara": (13035, 24195, 9361),
    "Kandy": (32965, 1644, 4465),
    "Matale": (5627, 1190, 13261),
    "Nuwara Eliya": (55344, 27, 545),
    "Galle": (28844, 4356, 7333),
    "Matara": (26194, 3101, 7095),
    "Hambantota": (682, 210, 17915),
    "Jaffna": (None, None, 3616),
    "Mannar": (None, None, 1762),
    "Vavuniya": (None, 21, 988),
    "Mullaitivu": (None, None, 2325),
    "Kilinochchi": (None, None, 1911),
    "Batticaloa": (None, None, 3184),
    "Ampara": (None, 291, 2435),
    "Trincomalee": (None, None, 2123),
    "Kurunegala": (234, None, 169693),
    "Puttalam": (None, 17, 75295),
    "Anuradhapura": (None, 61, 11246),
    "Polonnaruwa": (None, 31, 2941),
    "Badulla": (38937, 1601, 2052),
    "Monaragala": (788, 5876, 10648),
    "Ratnapura": (46084, 22066, 17358),
    "Kegalle": (12341, 34454, 13138)
}

# =====================================
# 3. LOAD EXISTING DATASETS
# =====================================

candidates = pd.read_csv(
    CANDIDATE_FILE,
    keep_default_na=False
)

master = pd.read_csv(
    MASTER_FILE,
    keep_default_na=False
)

for df in [candidates, master]:
    df["district_name"] = (
        df["district_name"]
        .astype(str)
        .str.strip()
        .replace({"Moneragala": "Monaragala"})
    )

if len(master) != 25 or len(candidates) != 25:
    raise ValueError("Expected 25 districts in each file")

if (
    master["district_name"].duplicated().any()
    or candidates["district_name"].duplicated().any()
):
    raise ValueError("Duplicate district detected")

if set(master["district_name"]) != set(crop_data):
    raise ValueError("Census and master districts do not match")

if set(candidates["district_name"]) != set(crop_data):
    raise ValueError("Candidate district names do not match")

# =====================================
# 4. CREATE CENSUS DATASET
# =====================================

records = []

for district, values in crop_data.items():

    tea, rubber, coconut = values

    reported = {
        "Tea": tea,
        "Rubber": rubber,
        "Coconut": coconut
    }

    valid = {
        crop: area
        for crop, area in reported.items()
        if area is not None
    }

    if not valid:
        raise ValueError(
            f"No reported crop extent for {district}"
        )

    largest = max(valid, key=valid.get)

    records.append({
        "district_name": district,
        "tea_2014_ha": tea,
        "rubber_2014_ha": rubber,
        "coconut_2014_ha": coconut,
        "largest_reported_crop_of_three_2014": largest,
        "reported_crop_count": len(valid),
        "comparison_status": (
            "ALL_THREE_REPORTED"
            if len(valid) == 3
            else "PARTIAL_REPORTING"
        ),
        "source_year": 2014,
        "source": "DCS Economic Census 2013/14",
        "source_url": SOURCE_URL,
        "dominance_verified": False
    })

census = pd.DataFrame(records)

# =====================================
# 5. COMPARE WITH GIS CANDIDATES
# =====================================

comparison = census.merge(
    candidates[
        [
            "district_name",
            "candidate_tree_crops",
            "candidate_crop_count"
        ]
    ],
    on="district_name",
    how="left",
    validate="one_to_one"
)

def check_gis_mention(row):

    crop = row[
        "largest_reported_crop_of_three_2014"
    ]

    candidate_list = [
        item.strip()
        for item in row["candidate_tree_crops"].split(";")
        if item.strip()
    ]

    return crop in candidate_list


comparison["largest_crop_mentioned_in_gis"] = (
    comparison.apply(check_gis_mention, axis=1)
)

# =====================================
# 6. VALIDATE AND SAVE
# =====================================

if len(comparison) != 25:
    raise ValueError("Comparison must contain 25 districts")

if census["district_name"].duplicated().any():
    raise ValueError("Duplicate census district")

census.to_csv(OUTPUT_FILE, index=False)

comparison.to_csv(REVIEW_FILE, index=False)

# =====================================
# 7. DISPLAY RESULTS
# =====================================

print("\n=== OFFICIAL CROP COMPARISON ===")

print("Districts processed:", len(comparison))

print(
    "Districts with all three crop figures:",
    int(
        (comparison["reported_crop_count"] == 3).sum()
    )
)

print(
    "Districts with partial reporting:",
    int(
        (comparison["reported_crop_count"] < 3).sum()
    )
)

print(
    "GIS candidate mismatches:",
    int(
        (~comparison["largest_crop_mentioned_in_gis"]).sum()
    )
)

print("\nDistrict crop comparison:")

print(
    comparison[
        [
            "district_name",
            "largest_reported_crop_of_three_2014",
            "comparison_status",
            "largest_crop_mentioned_in_gis"
        ]
    ].to_string(index=False)
)

print("\nSaved:", OUTPUT_FILE)
print("Saved:", REVIEW_FILE)

print("\nIMPORTANT:")
print("The figures are from the 2014 census.")
print("They compare only tea, rubber, and coconut.")
print("They do not establish current crop dominance.")
print("Original district master files unchanged.")
