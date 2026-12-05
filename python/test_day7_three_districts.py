
from pathlib import Path
import math
import pandas as pd

from connectors.nasa_power import fetch_nasa_power_monthly
from connectors.open_meteo import fetch_open_meteo_monthly


# ==========================================
# DAY 7 - THREE DISTRICT CONNECTOR TEST
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

YEAR = 2024

# Approximate city-level test points.
# Colombo reuses the Day 4 representative point.
DISTRICTS = {
    "Colombo": (6.848237, 80.028636),
    "Kandy": (7.2906, 80.6337),
    "Anuradhapura": (8.3114, 80.4037),
}

EXPECTED_MONTHS = {
    f"{YEAR}{month:02d}"
    for month in range(1, 13)
}

all_records = []


# ==========================================
# 1. VALIDATE AND STANDARDIZE RECORDS
# ==========================================

def process_records(district, source, records):

    if len(records) != 12:
        raise ValueError(
            f"{district} / {source}: Expected 12 months"
        )

    months = {
        str(record["year_month"])
        for record in records
    }

    if months != EXPECTED_MONTHS:
        raise ValueError(
            f"{district} / {source}: Invalid month coverage"
        )

    cleaned = []

    for record in records:

        temperature = float(record["temperature_c"])
        solar = float(record["solar_kwh_m2_day"])
        rainfall = float(record["precipitation_mm_month"])

        if not all(
            math.isfinite(value)
            for value in [temperature, solar, rainfall]
        ):
            raise ValueError(
                f"{district} / {source}: Invalid values"
            )

        if solar < 0 or rainfall < 0:
            raise ValueError(
                f"{district} / {source}: Negative measurement"
            )

        cleaned.append({
            "district": district,
            "source": source,
            "year_month": str(record["year_month"]),
            "latitude": record["latitude"],
            "longitude": record["longitude"],
            "temperature_c": temperature,
            "solar_kwh_m2_day": solar,
            "precipitation_mm_month": rainfall,
        })

    return cleaned


# ==========================================
# 2. FETCH THREE DISTRICTS
# ==========================================

print("=== DAY 7: THREE DISTRICT API TEST ===")

for district, (latitude, longitude) in DISTRICTS.items():

    print(f"\n=== {district.upper()} ===")

    print("Fetching NASA POWER...")
    nasa_records = fetch_nasa_power_monthly(
        latitude=latitude,
        longitude=longitude,
        year=YEAR,
    )

    print("Fetching Open-Meteo...")
    meteo_records = fetch_open_meteo_monthly(
        latitude=latitude,
        longitude=longitude,
        year=YEAR,
    )

    all_records.extend(
        process_records(
            district, "NASA POWER", nasa_records
        )
    )

    all_records.extend(
        process_records(
            district, "Open-Meteo", meteo_records
        )
    )

    print(f"{district}: Both API tests passed")


# ==========================================
# 3. VALIDATE ALL RECORDS
# ==========================================

df = pd.DataFrame(all_records)

if len(df) != 72:
    raise ValueError(
        f"Expected 72 records, found {len(df)}"
    )

if df.duplicated(
    subset=["district", "source", "year_month"]
).any():
    raise ValueError("Duplicate monthly records found")


# ==========================================
# 4. COMPARE THE TWO DATA SOURCES
# ==========================================

nasa = df[df["source"] == "NASA POWER"][
    [
        "district",
        "year_month",
        "latitude",
        "longitude",
        "temperature_c",
        "solar_kwh_m2_day",
        "precipitation_mm_month",
    ]
]

meteo = df[df["source"] == "Open-Meteo"][
    [
        "district",
        "year_month",
        "temperature_c",
        "solar_kwh_m2_day",
        "precipitation_mm_month",
    ]
]

comparison = nasa.merge(
    meteo,
    on=["district", "year_month"],
    suffixes=("_nasa", "_open_meteo"),
    validate="one_to_one",
)

if len(comparison) != 36:
    raise ValueError("Expected 36 comparison rows")

# Difference = Open-Meteo minus NASA POWER
for variable in [
    "temperature_c",
    "solar_kwh_m2_day",
    "precipitation_mm_month",
]:
    comparison[f"{variable}_difference"] = (
        comparison[f"{variable}_open_meteo"]
        - comparison[f"{variable}_nasa"]
    ).round(3)


# ==========================================
# 5. SAVE THE RESULTS
# ==========================================

raw_output = (
    OUTPUT_DIR / "day7_api_samples_2024.csv"
)

comparison_output = (
    OUTPUT_DIR / "day7_api_comparison_2024.csv"
)

df.to_csv(raw_output, index=False)

comparison.to_csv(
    comparison_output,
    index=False,
)


# ==========================================
# 6. DISPLAY FINAL RESULTS
# ==========================================

print("\n=== FINAL VALIDATION ===")

print("Districts tested:", df["district"].nunique())
print("API sources:", df["source"].nunique())
print("Total source records:", len(df))
print("Comparison rows:", len(comparison))

print("\n=== RECORDS BY DISTRICT AND SOURCE ===")

print(
    df.groupby(
        ["district", "source"]
    ).size().to_string()
)

print("\n=== JANUARY 2024 COMPARISON ===")

january = comparison[
    comparison["year_month"] == "202401"
]

print(
    january[
        [
            "district",
            "temperature_c_nasa",
            "temperature_c_open_meteo",
            "precipitation_mm_month_nasa",
            "precipitation_mm_month_open_meteo",
        ]
    ].to_string(index=False)
)

print("\n=== FILES SAVED ===")
print(raw_output)
print(comparison_output)

print("\nSUCCESS: Day 7 three-district API test passed.")
print("PostgreSQL database unchanged.")
