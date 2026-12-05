
from pathlib import Path
import os
import json
import math
import time

from dotenv import load_dotenv
import geopandas as gpd
import pandas as pd
import requests
from pyproj import Transformer
from shapely.geometry import Point

# =====================================
# 1. PROJECT PATHS
# =====================================

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

GIS = ROOT / "data" / "raw" / "gis"
RAW = ROOT / "data" / "raw" / "elevation"
OUTPUT = ROOT / "data" / "processed"

RAW.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

DISTRICT_FILE = GIS / "district_boundaries.geojson"

POINTS_FILE = OUTPUT / "district_elevation_samples_v0.csv"
SUMMARY_FILE = OUTPUT / "district_elevation_summary_v0.csv"

API_URL = os.environ.get(
    "CARBON_ELEVATION_API_URL",
    "https://api.opentopodata.org/v1/srtm30m"
)

# =====================================
# 2. LOAD DISTRICT BOUNDARIES
# =====================================

districts = gpd.read_file(DISTRICT_FILE)

if districts.crs is None:
    raise ValueError("District CRS is missing")

districts = districts.to_crs(epsg=32644)

districts["geometry"] = districts.geometry.make_valid()

districts["district_name"] = (
    districts["district_name"]
    .astype(str)
    .str.strip()
    .replace({"Moneragala": "Monaragala"})
)

if len(districts) != 25:
    raise ValueError("Expected 25 districts")

if districts["district_name"].duplicated().any():
    raise ValueError("Duplicate district names found")

transformer = Transformer.from_crs(
    "EPSG:32644",
    "EPSG:4326",
    always_xy=True
)

# =====================================
# 3. SELECT SAMPLE POINTS
# =====================================

print("=== PREPARING ELEVATION SAMPLES ===")

all_points = []

for _, district in districts.sort_values(
    "district_name"
).iterrows():

    name = district["district_name"]
    shape = district.geometry

    if shape.is_empty:
        raise ValueError(f"Empty geometry: {name}")

    # Start with a point guaranteed inside
    # the district geometry
    selected = [shape.representative_point()]

    minx, miny, maxx, maxy = shape.bounds

    # Build a regular grid of candidate points
    candidates = []

    for i in range(9):
        for j in range(9):

            x = minx + (maxx - minx) * (i + 0.5) / 9
            y = miny + (maxy - miny) * (j + 0.5) / 9

            point = Point(x, y)

            if shape.covers(point):
                candidates.append(point)

    # Add geographically spread-out samples
    while len(selected) < 9 and candidates:

        # Choose the candidate farthest from
        # the nearest previously selected point
        best = max(
            candidates,
            key=lambda p: min(
                p.distance(s) for s in selected
            )
        )

        selected.append(best)
        candidates.remove(best)

    for index, point in enumerate(selected, start=1):

        longitude, latitude = transformer.transform(
            point.x, point.y
        )

        all_points.append({
            "district_name": name,
            "sample_number": index,
            "latitude": round(latitude, 6),
            "longitude": round(longitude, 6)
        })

    print(f"{name}: {len(selected)} sample points")

print("\nTotal points:", len(all_points))

# =====================================
# 4. REQUEST ELEVATION VALUES
# =====================================

print("\n=== COLLECTING ELEVATION DATA ===")

results = []

# Public API supports up to 100 points/request.
# Use 75 to stay comfortably below the limit.
BATCH_SIZE = 75

batches = [
    all_points[i:i + BATCH_SIZE]
    for i in range(0, len(all_points), BATCH_SIZE)
]

for batch_index, batch in enumerate(batches, start=1):

    cache_file = RAW / (
        f"elevation_batch_{batch_index:02d}.json"
    )

    locations = [
        f"{p['latitude']},{p['longitude']}"
        for p in batch
    ]

    print(
        f"Processing batch {batch_index}/{len(batches)}"
    )

    if cache_file.exists():

        with open(cache_file, "r", encoding="utf-8") as f:
            cached = json.load(f)

        if cached.get("locations") != locations:
            raise ValueError(
                "Cached coordinates do not match. "
                f"Review {cache_file}"
            )

        data = cached["response"]
        print("Using cached API response")

    else:

        response = requests.get(
            API_URL,
            params={"locations": "|".join(locations)},
            timeout=90
        )

        response.raise_for_status()
        data = response.json()

        if data.get("status") != "OK":
            raise ValueError(
                f"API returned an error: {data}"
            )

        if len(data.get("results", [])) != len(batch):
            raise ValueError("Incorrect API result count")

        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "locations": locations,
                    "response": data
                },
                f,
                indent=2
            )

        # Respect the public API request limit
        time.sleep(1.5)

    api_results = data.get("results", [])

    if len(api_results) != len(batch):
        raise ValueError("Cached API result count mismatch")

    for point, api_item in zip(batch, api_results):

        elevation = api_item.get("elevation")

        if elevation is not None:
            elevation = float(elevation)

            if not math.isfinite(elevation):
                elevation = None

        results.append({
            **point,
            "sample_elevation_m": elevation,
            "source": "NASA SRTM v3 via Open Topo Data",
            "method": "systematic_district_point_sampling"
        })

# =====================================
# 5. VALIDATE SAMPLES
# =====================================

df = pd.DataFrame(results)

if df["sample_elevation_m"].isna().any():
    missing = df[
        df["sample_elevation_m"].isna()
    ]

    raise ValueError(
        "Some locations returned missing elevation:\n"
        + missing.to_string(index=False)
    )

if df.duplicated(
    ["district_name", "sample_number"]
).any():
    raise ValueError("Duplicate elevation samples")

# =====================================
# 6. CALCULATE DISTRICT SUMMARIES
# =====================================

summary = (
    df.groupby("district_name", as_index=False)
    .agg(
        sampled_min_elevation_m=(
            "sample_elevation_m", "min"
        ),
        sampled_max_elevation_m=(
            "sample_elevation_m", "max"
        ),
        sampled_mean_elevation_m=(
            "sample_elevation_m", "mean"
        ),
        elevation_sample_count=(
            "sample_elevation_m", "count"
        )
    )
)

if len(summary) != 25:
    raise ValueError("Not all districts were summarized")

for col in [
    "sampled_min_elevation_m",
    "sampled_max_elevation_m",
    "sampled_mean_elevation_m"
]:
    summary[col] = summary[col].round(2)

summary["source"] = "NASA SRTM v3 via Open Topo Data"
summary["status"] = "PROVISIONAL_SAMPLED_ELEVATION"

# =====================================
# 7. SAVE OUTPUTS
# =====================================

df.to_csv(POINTS_FILE, index=False)
summary.to_csv(SUMMARY_FILE, index=False)

# =====================================
# 8. DISPLAY RESULTS
# =====================================

print("\n=== ELEVATION RESULTS ===")

print("Districts processed:", len(summary))
print("Total elevation samples:", len(df))

print(
    summary[
        [
            "district_name",
            "sampled_min_elevation_m",
            "sampled_max_elevation_m",
            "sampled_mean_elevation_m"
        ]
    ].to_string(index=False)
)

print("\nSaved:", POINTS_FILE)
print("Saved:", SUMMARY_FILE)

print("\nSUCCESS: Elevation sampling completed.")
print("Results are provisional sample-based estimates.")
print("District master CSV files unchanged.")
