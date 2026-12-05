
from pathlib import Path
import os
import calendar
import json

from dotenv import load_dotenv
import math
import time

import geopandas as gpd
import pandas as pd
import requests

# ==========================================
# 1. PROJECT FOLDERS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

GIS = ROOT / "data" / "raw" / "gis"
RAW = ROOT / "data" / "raw" / "nasa_power"
OUTPUT = ROOT / "data" / "processed"

RAW.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

DISTRICT_FILE = GIS / "district_boundaries.geojson"

MONTHLY_FILE = (
    OUTPUT / "nasa_power_monthly_2024_districts.csv"
)

ANNUAL_FILE = (
    OUTPUT / "nasa_power_annual_2024_districts.csv"
)

YEAR = 2024

URL = os.environ.get(
    "CARBON_NASA_POWER_API_URL",
    "https://power.larc.nasa.gov/api/temporal/monthly/point"
)

# ==========================================
# 2. LOAD DISTRICT BOUNDARIES
# ==========================================

districts = gpd.read_file(DISTRICT_FILE)

if districts.crs is None:
    raise ValueError("District CRS is missing")

districts["geometry"] = districts.geometry.make_valid()

districts = districts.to_crs(epsg=4326)

districts["district_name"] = (
    districts["district_name"]
    .astype(str)
    .str.strip()
    .replace({"Moneragala": "Monaragala"})
)

if len(districts) != 25:
    raise ValueError("Expected 25 districts")

if districts["district_name"].duplicated().any():
    raise ValueError("Duplicate district names")

# ==========================================
# 3. PREPARE RESULTS
# ==========================================

monthly_results = []
annual_results = []

print("=== NASA POWER DATA COLLECTION ===")
print("Districts:", len(districts))
print("Year:", YEAR)

# ==========================================
# 4. PROCESS EACH DISTRICT
# ==========================================

for _, row in districts.sort_values(
    "district_name"
).iterrows():

    name = row["district_name"]

    # Select a point inside the district
    point = row.geometry.representative_point()

    latitude = round(point.y, 6)
    longitude = round(point.x, 6)

    print(f"\nProcessing: {name}")

    filename = (
        "nasa_power_"
        + name.lower().replace(" ", "_")
        + f"_{YEAR}.json"
    )

    raw_file = RAW / filename

    try:
        # Reuse downloaded data when available
        if raw_file.exists():

            print("Using existing JSON file")

            with open(
                raw_file, "r", encoding="utf-8"
            ) as f:
                data = json.load(f)

            downloaded = False

        else:
            print("Requesting NASA POWER API...")

            params = {
                "parameters": "T2M,ALLSKY_SFC_SW_DWN",
                "community": "RE",
                "longitude": longitude,
                "latitude": latitude,
                "start": str(YEAR),
                "end": str(YEAR),
                "format": "JSON"
            }

            response = requests.get(
                URL,
                params=params,
                timeout=90
            )

            response.raise_for_status()

            data = response.json()
            downloaded = True

        parameters = data["properties"]["parameter"]

        temperature_data = parameters["T2M"]
        solar_data = parameters["ALLSKY_SFC_SW_DWN"]

        district_monthly = []

        # ==================================
        # 5. EXTRACT 12 MONTHS
        # ==================================

        for month in range(1, 13):

            key = f"{YEAR}{month:02d}"

            temperature = float(
                temperature_data[key]
            )

            solar = float(
                solar_data[key]
            )

            # Reject missing and invalid data
            if (
                not math.isfinite(temperature)
                or not math.isfinite(solar)
                or temperature <= -900
                or solar <= -900
                or solar < 0
            ):
                raise ValueError(
                    f"Invalid NASA data: {name}, {key}"
                )

            days = calendar.monthrange(
                YEAR, month
            )[1]

            district_monthly.append({
                "district_name": name,
                "year": YEAR,
                "month": month,
                "temperature_c": temperature,
                "solar_kwh_m2_day": solar,
                "days_in_month": days,
                "latitude": latitude,
                "longitude": longitude,
                "source": "NASA POWER",
                "method": "single_representative_point"
            })

        # Save raw response after validation
        if downloaded:

            with open(
                raw_file, "w", encoding="utf-8"
            ) as f:
                json.dump(data, f, indent=2)

            # Small pause to avoid rapid requests
            time.sleep(2)

        # ==================================
        # 6. CALCULATE ANNUAL MEANS
        # ==================================

        total_days = sum(
            r["days_in_month"]
            for r in district_monthly
        )

        annual_temperature = sum(
            r["temperature_c"] * r["days_in_month"]
            for r in district_monthly
        ) / total_days

        annual_solar = sum(
            r["solar_kwh_m2_day"] * r["days_in_month"]
            for r in district_monthly
        ) / total_days

        # Commit records only after a full
        # 12-month district passes validation
        monthly_results.extend(district_monthly)

        annual_results.append({
            "district_name": name,
            "year": YEAR,
            "mean_temperature_c": round(
                annual_temperature, 3
            ),
            "mean_daily_solar_kwh_m2": round(
                annual_solar, 3
            ),
            "latitude": latitude,
            "longitude": longitude,
            "months_available": 12,
            "source": "NASA POWER",
            "method": "single_representative_point",
            "data_status": "PROVISIONAL_2024"
        })

        print(
            f"Temperature: "
            f"{annual_temperature:.2f} C"
        )

        print(
            f"Solar radiation: "
            f"{annual_solar:.2f} kWh/m2/day"
        )

    except (requests.RequestException, ValueError,
            KeyError, OSError) as error:

        print(f"\nERROR processing {name}: {error}")
        print(
            "Previously downloaded district JSON "
            "files are preserved."
        )
        print(
            "If the server is rate-limiting, "
            "stop requests and retry later."
        )

        raise SystemExit(1)

# ==========================================
# 7. VALIDATE RESULTS
# ==========================================

monthly_df = pd.DataFrame(monthly_results)
annual_df = pd.DataFrame(annual_results)

if len(monthly_df) != 300:
    raise ValueError("Expected 300 monthly records")

if len(annual_df) != 25:
    raise ValueError("Expected 25 annual records")

if monthly_df.duplicated(
    ["district_name", "year", "month"]
).any():
    raise ValueError("Duplicate monthly records")

# ==========================================
# 8. SAVE OUTPUTS
# ==========================================

monthly_df.to_csv(
    MONTHLY_FILE, index=False
)

annual_df.to_csv(
    ANNUAL_FILE, index=False
)

# ==========================================
# 9. PRINT RESULTS
# ==========================================

print("\n=== FINAL NASA POWER RESULTS ===")

print("Districts processed:", len(annual_df))
print("Monthly records:", len(monthly_df))

print("\nAnnual environmental values:")

print(
    annual_df[
        [
            "district_name",
            "mean_temperature_c",
            "mean_daily_solar_kwh_m2"
        ]
    ].to_string(index=False)
)

print("\nSaved:", MONTHLY_FILE)
print("Saved:", ANNUAL_FILE)

print("\nSUCCESS: All 25 districts processed.")
print("District master CSV files unchanged.")
print("Results are provisional point estimates.")
