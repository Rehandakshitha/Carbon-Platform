
from pathlib import Path
import calendar
import math
import pandas as pd

# ==========================================
# DAY 7 - API DATA QUALITY VALIDATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"

INPUT_FILE = DATA_DIR / "day7_api_samples_2024.csv"

YEAR = 2024
DISTRICTS = {"Colombo", "Kandy", "Anuradhapura"}
SOURCES = {"NASA POWER", "Open-Meteo"}

print("=== DAY 7: API QUALITY VALIDATION ===")

# ------------------------------------------
# 1. LOAD DATA
# ------------------------------------------

df = pd.read_csv(
    INPUT_FILE,
    dtype={"year_month": str}
)

variables = [
    "temperature_c",
    "solar_kwh_m2_day",
    "precipitation_mm_month",
]

required_columns = [
    "district",
    "source",
    "year_month",
    "latitude",
    "longitude",
] + variables

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    raise ValueError(f"Missing columns: {missing}")

if len(df) != 72:
    raise ValueError("Expected 72 records")

if set(df["district"]) != DISTRICTS:
    raise ValueError("Unexpected district coverage")

if set(df["source"]) != SOURCES:
    raise ValueError("Unexpected API sources")

expected_months = {
    f"{YEAR}{m:02d}" for m in range(1, 13)
}

for (district, source), group in df.groupby(
    ["district", "source"]
):
    if len(group) != 12:
        raise ValueError(
            f"Incomplete records: {district}, {source}"
        )

    if set(group["year_month"]) != expected_months:
        raise ValueError(
            f"Missing or duplicate months: {district}, {source}"
        )

for col in variables:
    df[col] = pd.to_numeric(df[col], errors="raise")

    if not df[col].map(math.isfinite).all():
        raise ValueError(f"Invalid values in {col}")

for col in variables[1:]:
    if (df[col] < 0).any():
        raise ValueError(f"Negative value in {col}")

print("PASS: All 72 records validated")

# ------------------------------------------
# 2. COMPARE THE TWO SOURCES
# ------------------------------------------

nasa = df[df["source"] == "NASA POWER"]
meteo = df[df["source"] == "Open-Meteo"]

comparison = nasa.merge(
    meteo,
    on=["district", "year_month"],
    suffixes=("_nasa", "_meteo"),
    validate="one_to_one",
)

if len(comparison) != 36:
    raise ValueError("Expected 36 monthly comparisons")

for col in ["latitude", "longitude"]:
    if not (
        comparison[f"{col}_nasa"]
        == comparison[f"{col}_meteo"]
    ).all():
        raise ValueError("Source coordinates do not match")

for variable in variables:
    comparison[f"{variable}_difference"] = (
        comparison[f"{variable}_meteo"]
        - comparison[f"{variable}_nasa"]
    )

# ------------------------------------------
# 3. FLAG LARGE DIFFERENCES
# ------------------------------------------

# These are preliminary screening thresholds,
# not scientific acceptance criteria.

comparison["temperature_flag"] = (
    comparison["temperature_c_difference"].abs() > 2
)

solar_difference = (
    comparison["solar_kwh_m2_day_difference"].abs()
)
solar_base = (
    comparison["solar_kwh_m2_day_nasa"].clip(lower=0.01)
)

comparison["solar_flag"] = (
    (solar_difference >= 0.5)
    & (solar_difference / solar_base >= 0.20)
)

rain_difference = (
    comparison["precipitation_mm_month_difference"].abs()
)
rain_base = (
    comparison["precipitation_mm_month_nasa"].clip(lower=1)
)

comparison["rainfall_flag"] = (
    (rain_difference >= 50)
    & (rain_difference / rain_base >= 0.25)
)

flag_columns = [
    "temperature_flag",
    "solar_flag",
    "rainfall_flag",
]

comparison["needs_review"] = (
    comparison[flag_columns].any(axis=1)
)

flagged = comparison[
    comparison["needs_review"]
].copy()

print("\n=== QUALITY FLAGS ===")
print("Temperature flags:", comparison["temperature_flag"].sum())
print("Solar flags:", comparison["solar_flag"].sum())
print("Rainfall flags:", comparison["rainfall_flag"].sum())
print("Months needing review:", len(flagged))

# ------------------------------------------
# 4. CALCULATE ANNUAL SUMMARIES
# ------------------------------------------

df["days_in_month"] = df["year_month"].apply(
    lambda ym: calendar.monthrange(
        int(ym[:4]), int(ym[4:])
    )[1]
)

summary = []

for (district, source), group in df.groupby(
    ["district", "source"]
):
    days = group["days_in_month"]

    summary.append({
        "district": district,
        "source": source,
        "year": YEAR,
        "mean_temperature_c": round(
            (group["temperature_c"] * days).sum()
            / days.sum(), 3
        ),
        "mean_solar_kwh_m2_day": round(
            (group["solar_kwh_m2_day"] * days).sum()
            / days.sum(), 3
        ),
        "annual_precipitation_mm": round(
            group["precipitation_mm_month"].sum(), 2
        ),
    })

annual = pd.DataFrame(summary)

# ------------------------------------------
# 5. SAVE QA RESULTS
# ------------------------------------------

flags_file = (
    DATA_DIR / "day7_api_quality_review_2024.csv"
)
annual_file = (
    DATA_DIR / "day7_api_annual_summary_2024.csv"
)

comparison.to_csv(flags_file, index=False)
annual.to_csv(annual_file, index=False)

print("\n=== ANNUAL SUMMARY ===")
print(annual.to_string(index=False))

print("\n=== FLAGGED MONTHS ===")

if flagged.empty:
    print("No months exceeded the screening thresholds")
else:
    print(
        flagged[
            ["district", "year_month"] + flag_columns
        ].to_string(index=False)
    )

print("\n=== OUTPUT FILES ===")
print(flags_file)
print(annual_file)

print("\nSUCCESS: API validation completed")
print("Scientific review of flagged values is still required")
print("PostgreSQL database unchanged")
