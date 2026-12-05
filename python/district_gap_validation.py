
"""Day 4: Validate district coverage using union of agroecological polygons.

Does not edit district_master_v0.csv or the earlier mapping outputs.
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd

# 1. Define project folders
ROOT = Path(__file__).resolve().parent.parent
GIS = ROOT / "data" / "raw" / "gis"
OUT = ROOT / "data" / "districts"

DISTRICT_FILE = GIS / "district_boundaries.geojson"
ZONE_FILE = GIS / "agroecological_zones.geojson"
SUMMARY_FILE = OUT / "district_agrozone_summary_v0.csv"

# 2. Check required files exist
for filepath in (DISTRICT_FILE, ZONE_FILE, SUMMARY_FILE):
    if not filepath.is_file():
        raise FileNotFoundError(
            f"Required file not found: {filepath}"
        )

# 3. Load geographical datasets
# EPSG:32644 uses metres, suitable for area calculations
districts = gpd.read_file(DISTRICT_FILE).to_crs(epsg=32644)
zones = gpd.read_file(ZONE_FILE).to_crs(epsg=32644)

summary = pd.read_csv(SUMMARY_FILE).set_index("district_name")

# 4. Validate required columns
if "district_name" not in districts.columns:
    raise ValueError("district_name column is missing")

if "agro_eco_zone" not in zones.columns:
    raise ValueError("agro_eco_zone column is missing")

# 5. Repair invalid geometries where possible
districts["geometry"] = districts.geometry.make_valid()
zones["geometry"] = zones.geometry.make_valid()

# 6. Combine all zone polygons into one geographic shape
# This prevents double-counting overlapping zone polygons
all_zones_union = zones.geometry.union_all()

review_rows = []
missing_shapes = []

# 7. Calculate coverage for each district
for _, district in districts.iterrows():

    name = district["district_name"]
    district_shape = district.geometry

    # District area in square kilometres
    total_km2 = district_shape.area / 1_000_000

    if total_km2 <= 0:
        raise ValueError(
            f"District area is not positive: {name}"
        )

    # Find district areas not covered by agroecological zones
    uncovered_shape = district_shape.difference(all_zones_union)

    uncovered_km2 = max(
        0, uncovered_shape.area / 1_000_000
    )

    # Calculate coverage percentage
    coverage_union_pct = max(
        0,
        min(100, 100 * (1 - uncovered_km2 / total_km2))
    )

    # Get coverage from our previous mapping script
    coverage_sum_pct = float(
        summary.loc[name, "coverage_pct"]
    )

    # Assign review status
    if coverage_union_pct < 95:
        status = "PRIORITY_REVIEW"

    elif coverage_union_pct < 99:
        status = "REVIEW_GAPS"

    else:
        status = "COVERAGE_OK_CHECK_SOURCE"

    # Save results
    review_rows.append({
        "district_name": name,
        "district_area_km2": round(total_km2, 4),
        "uncovered_area_km2": round(uncovered_km2, 4),
        "coverage_union_pct": round(coverage_union_pct, 4),
        "coverage_sum_pct": round(coverage_sum_pct, 4),
        "sum_minus_union_pct": round(
            coverage_sum_pct - coverage_union_pct, 4
        ),
        "review_status": status,
    })

    # Keep missing geographic areas for further examination
    if coverage_union_pct < 99 and not uncovered_shape.is_empty:

        missing_shapes.append({
            "district_name": name,
            "uncovered_area_km2": round(uncovered_km2, 4),
            "geometry": uncovered_shape,
        })

# 8. Save validation results as CSV
review = pd.DataFrame(review_rows).sort_values(
    "coverage_union_pct"
)

coverage_file = OUT / "district_coverage_review_v0.csv"

review.to_csv(coverage_file, index=False)

# 9. Save uncovered areas as GeoJSON
if missing_shapes:

    missing_geo = gpd.GeoDataFrame(
        missing_shapes,
        crs=districts.crs
    )

    missing_file = (
        OUT / "district_uncovered_areas_review_v0.geojson"
    )

    missing_geo.to_crs(epsg=4326).to_file(
        missing_file,
        driver="GeoJSON"
    )

else:
    missing_file = None

# 10. Display results in terminal
print("\n=== UNION-BASED COVERAGE VALIDATION ===")

print("Districts checked:", len(review))

print(
    "Districts below 99%:",
    (review.coverage_union_pct < 99).sum()
)

print(
    "Districts below 95%:",
    (review.coverage_union_pct < 95).sum()
)

print("\nDistricts with lowest union-based coverage:")

print(
    review[
        [
            "district_name",
            "coverage_union_pct",
            "uncovered_area_km2",
            "sum_minus_union_pct",
            "review_status"
        ]
    ].head(12).to_string(index=False)
)

print("\nSaved:", coverage_file)

if missing_file:
    print("Saved:", missing_file)

print(
    "\nThis is a geometry check, "
    "not final approval of zone assignments."
)

print("Your district_master_v0.csv has NOT been modified.")
