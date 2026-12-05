"""Day 4 - Preliminary Sri Lanka district/agroecological zone spatial mapping.

Read NSDI district and agroecological GeoJSON datasets, measure polygon
intersections in square kilometres, and output auditable draft CSVs.
Existing district_master_v0.csv is never modified.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
GIS_DIR = ROOT / "data" / "raw" / "gis"
OUTPUT_DIR = ROOT / "data" / "districts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DISTRICTS_FILE = GIS_DIR / "district_boundaries.geojson"
ZONES_FILE = GIS_DIR / "agroecological_zones.geojson"

for path in (DISTRICTS_FILE, ZONES_FILE):
    if not path.is_file():
        raise FileNotFoundError(f"Missing GIS file: {path}")

# 1. Load source polygons and check the expected fields.
districts = gpd.read_file(DISTRICTS_FILE)
zones = gpd.read_file(ZONES_FILE)

print("District features:", len(districts))
print("Agroecological features:", len(zones))

for frame, required in (
    (districts, ["district_name"]),
    (zones, ["agro_eco_zone", "climatic_zone"]),
):
    missing = [field for field in required if field not in frame.columns]
    if missing:
        raise ValueError(f"Missing required GIS columns: {missing}")
    if frame.crs is None:
        raise ValueError("GIS layer has no coordinate reference system (CRS).")
    if frame.geometry.isna().any() or frame.geometry.is_empty.any():
        raise ValueError("GIS layer contains empty or missing geometries.")

if len(districts) != 25 or districts["district_name"].nunique() != 25:
    raise ValueError("Expected exactly 25 different district features.")

districts = districts[["district_name", "geometry"]].copy()
zones = zones[["agro_eco_zone", "climatic_zone", "geometry"]].copy()

for frame, field in ((districts, "district_name"), (zones, "agro_eco_zone")):
    frame[field] = frame[field].astype("string").str.strip()
    if frame[field].isna().any() or frame[field].eq("").any():
        raise ValueError(f"Missing or blank values in {field}.")
zones["climatic_zone"] = zones["climatic_zone"].fillna("UNKNOWN").astype(str).str.strip()

# 2. Project both layers to metres before computing any area.
# EPSG:32644 = WGS 84 / UTM zone 44N, suitable for Sri Lanka.
districts = districts.to_crs(epsg=32644)
zones = zones.to_crs(epsg=32644)
districts["district_area_km2"] = districts.geometry.make_valid().area / 1_000_000

# 3. Intersect polygons: each row is a district-zone overlap.
# GeoPandas repairs invalid input polygons where possible.
overlaps = gpd.overlay(
    districts, zones, how="intersection", keep_geom_type=True, make_valid=True
)
overlaps["overlap_area_km2"] = overlaps.geometry.area / 1_000_000
overlaps = overlaps[overlaps["overlap_area_km2"] > 0].copy()
if overlaps.empty:
    raise ValueError("No positive-area overlaps found. Review the source files/CRS.")

overlaps["district_pct"] = (
    100 * overlaps["overlap_area_km2"] / overlaps["district_area_km2"]
)
# Review thresholds are screening heuristics, not proof that a zone is wrong.
overlaps["review_flag"] = overlaps.apply(
    lambda row: "REVIEW_SMALL_OVERLAP"
    if row["overlap_area_km2"] < 1.0 or row["district_pct"] < 0.1
    else "CANDIDATE",
    axis=1,
)
overlaps = overlaps.sort_values(["district_name", "overlap_area_km2"], ascending=[True, False])

# Save every positive-area intersection, including tiny ones, for checking.
overlap_columns = [
    "district_name", "agro_eco_zone", "climatic_zone",
    "overlap_area_km2", "district_area_km2", "district_pct", "review_flag",
]
overlap_path = OUTPUT_DIR / "district_zone_overlaps_v0.csv"
overlaps[overlap_columns].to_csv(overlap_path, index=False, float_format="%.4f")

# 4. One summary row per district; codes are preliminary, not approved.
by_district = overlaps.groupby("district_name").agg(
    agroecological_zones=("agro_eco_zone", lambda s: "; ".join(sorted(set(s)))),
    climatic_zones=("climatic_zone", lambda s: "; ".join(sorted(set(s)))),
    zone_count=("agro_eco_zone", "nunique"),
    overlap_records=("agro_eco_zone", "size"),
    overlap_area_total_km2=("overlap_area_km2", "sum"),
    small_overlaps_to_review=("review_flag", lambda s: int((s == "REVIEW_SMALL_OVERLAP").sum())),
).reset_index()

summary = districts[["district_name", "district_area_km2"]].merge(
    by_district, on="district_name", how="left"
)
for col in ("zone_count", "overlap_records", "small_overlaps_to_review"):
    summary[col] = summary[col].fillna(0).astype(int)
for col in ("agroecological_zones", "climatic_zones"):
    summary[col] = summary[col].fillna("")
summary["overlap_area_total_km2"] = summary["overlap_area_total_km2"].fillna(0)
# May exceed 100% if source zone polygons overlap; investigate rather than clip.
summary["coverage_pct"] = (
    100 * summary["overlap_area_total_km2"] / summary["district_area_km2"]
)
summary["mapping_status"] = "PRELIMINARY_NEEDS_VALIDATION"
summary = summary.sort_values("district_name")
summary_path = OUTPUT_DIR / "district_agrozone_summary_v0.csv"
summary.to_csv(summary_path, index=False, float_format="%.4f")

# 5. Display checks to report back before updating the district master.
print("\n=== MAPPING RESULTS ===")
print("Districts in summary:", len(summary))
print("Overlap records:", len(overlaps))
print("Districts without overlaps:", int((summary["zone_count"] == 0).sum()))
print("Small overlaps flagged:", int((overlaps["review_flag"] == "REVIEW_SMALL_OVERLAP").sum()))
print("Districts with coverage above 101%:", int((summary["coverage_pct"] > 101).sum()))
print("Districts with coverage below 99%:", int((summary["coverage_pct"] < 99).sum()))
print("\nFirst five district summaries:")
print(summary[["district_name", "agroecological_zones", "zone_count", "coverage_pct"]].head().to_string(index=False))
print("\nSaved:", overlap_path)
print("Saved:", summary_path)
