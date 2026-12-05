
from pathlib import Path
import os
import json
import calendar

from dotenv import load_dotenv
import geopandas as gpd
import requests

# 1. Project folders
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)
GIS = ROOT / "data" / "raw" / "gis"
RAW = ROOT / "data" / "raw" / "nasa_power"

RAW.mkdir(parents=True, exist_ok=True)

# 2. Load district boundaries
districts = gpd.read_file(
    GIS / "district_boundaries.geojson"
)

if districts.crs is None:
    raise ValueError("District coordinate system is missing")

# 3. Select Colombo District
colombo = districts[
    districts["district_name"] == "Colombo"
].to_crs(epsg=4326)

if len(colombo) != 1:
    raise ValueError("Expected exactly one Colombo district")

# Choose a point inside the district polygon
point = colombo.geometry.iloc[0].representative_point()

latitude = round(point.y, 6)
longitude = round(point.x, 6)

print("=== NASA POWER API TEST ===")
print("District: Colombo")
print("Latitude:", latitude)
print("Longitude:", longitude)

# 4. Prepare API request
url = os.environ.get(
    "CARBON_NASA_POWER_API_URL",
    "https://power.larc.nasa.gov/api/temporal/monthly/point"
)

params = {
    "parameters": "T2M,ALLSKY_SFC_SW_DWN",
    "community": "RE",
    "longitude": longitude,
    "latitude": latitude,
    "start": "2024",
    "end": "2024",
    "format": "JSON",
}

# 5. Request NASA data
print("\nConnecting to NASA POWER...")

response = requests.get(
    url,
    params=params,
    timeout=90
)

response.raise_for_status()

data = response.json()

# 6. Check API response
parameters = data.get(
    "properties", {}
).get("parameter", {})

required = ["T2M", "ALLSKY_SFC_SW_DWN"]

for parameter in required:
    if parameter not in parameters:
        raise ValueError(
            f"Missing API parameter: {parameter}"
        )

# 7. Save original NASA response
raw_file = RAW / "nasa_power_colombo_2024.json"

with open(raw_file, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("API response saved:", raw_file)

# 8. Print monthly temperature and solar values
print("\n=== COLOMBO 2024 RESULTS ===")

print(
    f"{'Month':<12}"
    f"{'Temp (C)':>12}"
    f"{'Solar (kWh/m2/day)':>23}"
)

for month in range(1, 13):

    key = f"2024{month:02d}"

    temperature = parameters["T2M"].get(key)
    solar = parameters["ALLSKY_SFC_SW_DWN"].get(key)

    if temperature is None or solar is None:
        raise ValueError(f"Missing values for {key}")

    temperature = float(temperature)
    solar = float(solar)

    # NASA POWER may encode missing values as -999
    if temperature <= -900 or solar <= -900:
        raise ValueError(
            f"Invalid or missing data for {key}"
        )

    print(
        f"{calendar.month_name[month]:<12}"
        f"{temperature:>12.2f}"
        f"{solar:>23.2f}"
    )

print("\nSUCCESS: All 12 months received.")
print("Source: NASA POWER")
print("Year: 2024")
print("Method: Single representative district point")
print("Original district master unchanged.")
