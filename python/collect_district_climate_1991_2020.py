
from pathlib import Path
import calendar
import json
import math
import os
import re
import time

from dotenv import load_dotenv
import pandas as pd
import requests

# ==========================================
# 1. PROJECT SETTINGS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw" / "nasa_climatology"

RAW.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

INPUT_FILE = (
    PROCESSED / "nasa_power_annual_2024_districts.csv"
)

MONTHLY_OUTPUT = (
    PROCESSED /
    "nasa_climate_monthly_1991_2020_districts.csv"
)

YEARLY_OUTPUT = (
    PROCESSED /
    "nasa_climate_yearly_1991_2020_districts.csv"
)

SUMMARY_OUTPUT = (
    PROCESSED /
    "nasa_climate_summary_1991_2020_districts.csv"
)

START_YEAR = 1991
END_YEAR = 2020

API_URL = os.environ.get(
    "CARBON_NASA_POWER_API_URL",
    "https://power.larc.nasa.gov/api/temporal/monthly/point"
)

PARAMETERS = [
    "T2M",
    "ALLSKY_SFC_SW_DWN",
    "PRECTOTCORR"
]

# ==========================================
# 2. LOAD DISTRICT COORDINATES
# ==========================================

districts = pd.read_csv(INPUT_FILE)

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

for col in ["latitude", "longitude"]:
    districts[col] = pd.to_numeric(
        districts[col], errors="raise"
    )

print("=== NASA HISTORICAL CLIMATE COLLECTION ===")
print("Reference period: 1991-2020")
print("Districts:", len(districts))

monthly_results = []
yearly_results = []
summary_results = []

# ==========================================
# 3. PROCESS EACH DISTRICT
# ==========================================

for _, district in districts.sort_values(
    "district_name"
).iterrows():

    name = district["district_name"]
    latitude = round(float(district["latitude"]), 6)
    longitude = round(float(district["longitude"]), 6)

    slug = re.sub(
        r"[^a-z0-9]+", "_", name.lower()
    ).strip("_")

    # Include coordinates in cache filename
    # so files from different points do not mix.
    raw_file = RAW / (
        f"nasa_monthly_{slug}_"
        f"{latitude:.6f}_{longitude:.6f}_"
        "1991_2020.json"
    )

    # Reuse Colombo's successful test file.
    old_colombo_file = RAW / (
        "nasa_monthly_colombo_1991_2020.json"
    )

    if (
        name == "Colombo"
        and latitude == 6.848237
        and longitude == 80.028636
        and old_colombo_file.exists()
        and not raw_file.exists()
    ):
        raw_file = old_colombo_file

    print(f"\nProcessing: {name}")

    downloaded = False

    if raw_file.exists():

        print("Using previously downloaded JSON")

        with open(raw_file, "r", encoding="utf-8") as f:
            data = json.load(f)

    else:

        print("Downloading NASA historical climate...")

        params = {
            "parameters": ",".join(PARAMETERS),
            "community": "RE",
            "longitude": longitude,
            "latitude": latitude,
            "start": START_YEAR,
            "end": END_YEAR,
            "format": "JSON"
        }

        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=180
            )
            response.raise_for_status()
            data = response.json()
            downloaded = True

        except requests.RequestException as error:
            print(f"Download failed: {error}")
            print("Completed JSON files are preserved.")
            raise SystemExit(1)

    # ======================================
    # 4. VALIDATE NASA PARAMETERS AND UNITS
    # ======================================

    parameters = data.get(
        "properties", {}
    ).get("parameter", {})

    metadata = data.get("parameters", {})

    expected_units = {
        "T2M": "C",
        "ALLSKY_SFC_SW_DWN": "kW-hr/m^2/day",
        "PRECTOTCORR": "mm/day"
    }

    for param in PARAMETERS:

        if param not in parameters:
            raise ValueError(
                f"{name}: Missing parameter {param}"
            )

        unit = metadata.get(param, {}).get("units")

        if unit != expected_units[param]:
            raise ValueError(
                f"{name}: Unexpected {param} unit: {unit}"
            )

    # ======================================
    # 5. EXTRACT 30 YEARS OF MONTHLY DATA
    # ======================================

    district_records = []

    for year in range(START_YEAR, END_YEAR + 1):

        for month in range(1, 13):

            key = f"{year}{month:02d}"

            values = {}

            for param in PARAMETERS:

                value = parameters[param].get(key)

                if value is None:
                    raise ValueError(
                        f"{name}: Missing {param} for {key}"
                    )

                value = float(value)

                if (
                    not math.isfinite(value)
                    or value <= -900
                ):
                    raise ValueError(
                        f"{name}: Invalid {param} for {key}"
                    )

                values[param] = value

            days = calendar.monthrange(
                year, month
            )[1]

            rainfall_daily = values["PRECTOTCORR"]

            if rainfall_daily < 0:
                raise ValueError(
                    f"{name}: Negative precipitation"
                )

            # NASA precipitation is mm/day.
            # Convert it into a monthly total.
            rainfall_month_mm = (
                rainfall_daily * days
            )

            district_records.append({
                "district_name": name,
                "year": year,
                "month": month,
                "days": days,
                "temperature_c": values["T2M"],
                "solar_kwh_m2_day":
                    values["ALLSKY_SFC_SW_DWN"],
                "precipitation_mm_day": rainfall_daily,
                "rainfall_month_mm": rainfall_month_mm
            })

    if len(district_records) != 360:
        raise ValueError(
            f"{name}: Expected 360 monthly records"
        )

    # Save API response after full validation.
    if downloaded:

        with open(raw_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        # Avoid making rapid consecutive requests
        time.sleep(3)

    # ======================================
    # 6. CALCULATE YEARLY CLIMATE VALUES
    # ======================================

    district_years = []

    for year in range(START_YEAR, END_YEAR + 1):

        rows = [
            r for r in district_records
            if r["year"] == year
        ]

        total_days = sum(r["days"] for r in rows)

        mean_temp = sum(
            r["temperature_c"] * r["days"]
            for r in rows
        ) / total_days

        mean_solar = sum(
            r["solar_kwh_m2_day"] * r["days"]
            for r in rows
        ) / total_days

        annual_rainfall = sum(
            r["rainfall_month_mm"]
            for r in rows
        )

        district_years.append({
            "district_name": name,
            "year": year,
            "days": total_days,
            "mean_temperature_c": mean_temp,
            "mean_daily_solar_kwh_m2": mean_solar,
            "annual_rainfall_mm": annual_rainfall
        })

    # ======================================
    # 7. CALCULATE 30-YEAR MONTHLY AVERAGES
    # ======================================

    for month in range(1, 13):

        rows = [
            r for r in district_records
            if r["month"] == month
        ]

        total_days = sum(r["days"] for r in rows)

        monthly_results.append({
            "district_name": name,
            "month": month,
            "reference_period": "1991-2020",
            "mean_temperature_c": round(
                sum(
                    r["temperature_c"] * r["days"]
                    for r in rows
                ) / total_days, 3
            ),
            "mean_daily_solar_kwh_m2": round(
                sum(
                    r["solar_kwh_m2_day"] * r["days"]
                    for r in rows
                ) / total_days, 3
            ),
            "mean_monthly_rainfall_mm": round(
                sum(
                    r["rainfall_month_mm"]
                    for r in rows
                ) / len(rows), 3
            ),
            "years_available": len(rows),
            "source": "NASA POWER",
            "method": "single_representative_point"
        })

    # ======================================
    # 8. CALCULATE 30-YEAR ANNUAL AVERAGES
    # ======================================

    total_days = sum(
        r["days"] for r in district_years
    )

    climate_temperature = sum(
        r["mean_temperature_c"] * r["days"]
        for r in district_years
    ) / total_days

    climate_solar = sum(
        r["mean_daily_solar_kwh_m2"] * r["days"]
        for r in district_years
    ) / total_days

    climate_rainfall = sum(
        r["annual_rainfall_mm"]
        for r in district_years
    ) / len(district_years)

    summary_results.append({
        "district_name": name,
        "reference_period": "1991-2020",
        "climate_mean_temperature_c":
            round(climate_temperature, 3),
        "climate_mean_daily_solar_kwh_m2":
            round(climate_solar, 3),
        "climate_mean_annual_rainfall_mm":
            round(climate_rainfall, 2),
        "years_available": len(district_years),
        "latitude": latitude,
        "longitude": longitude,
        "source": "NASA POWER",
        "source_url": API_URL,
        "method": "single_representative_point",
        "status": "PROVISIONAL_POINT_CLIMATOLOGY"
    })

    yearly_results.extend(district_years)

    print(
        f"Temperature: {climate_temperature:.2f} C"
    )
    print(
        f"Solar: {climate_solar:.2f} kWh/m2/day"
    )
    print(
        f"Mean annual rainfall: "
        f"{climate_rainfall:.2f} mm"
    )

# ==========================================
# 9. FINAL VALIDATION
# ==========================================

monthly_df = pd.DataFrame(monthly_results)
yearly_df = pd.DataFrame(yearly_results)
summary_df = pd.DataFrame(summary_results)

if len(monthly_df) != 25 * 12:
    raise ValueError("Monthly summary count incorrect")

if len(yearly_df) != 25 * 30:
    raise ValueError("Yearly summary count incorrect")

if len(summary_df) != 25:
    raise ValueError("District summary count incorrect")

if not (
    summary_df["years_available"] == 30
).all():
    raise ValueError("Incomplete climate reference period")

for df, keys in [
    (monthly_df, ["district_name", "month"]),
    (yearly_df, ["district_name", "year"]),
    (summary_df, ["district_name"])
]:
    if df.duplicated(keys).any():
        raise ValueError(
            f"Duplicate results for {keys}"
        )

# ==========================================
# 10. SAVE CSV FILES
# ==========================================

monthly_df.to_csv(
    MONTHLY_OUTPUT, index=False
)

yearly_df.to_csv(
    YEARLY_OUTPUT, index=False
)

summary_df.to_csv(
    SUMMARY_OUTPUT, index=False
)

# ==========================================
# 11. DISPLAY FINAL RESULTS
# ==========================================

print("\n=== FINAL CLIMATE RESULTS ===")

print("Districts:", len(summary_df))
print("Monthly climate records:", len(monthly_df))
print("Yearly climate records:", len(yearly_df))

print("\n1991-2020 district climate summaries:")

print(
    summary_df[
        [
            "district_name",
            "climate_mean_temperature_c",
            "climate_mean_daily_solar_kwh_m2",
            "climate_mean_annual_rainfall_mm"
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(MONTHLY_OUTPUT)
print(YEARLY_OUTPUT)
print(SUMMARY_OUTPUT)

print("\nSUCCESS: 25 districts processed.")
print("Original district master unchanged.")
print("Historical estimates are point-based.")
