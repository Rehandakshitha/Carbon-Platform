
from pathlib import Path
import os
import json

from dotenv import load_dotenv
import pandas as pd
import requests

# 1. Project paths
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

PROCESSED = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw" / "nasa_climatology"

RAW.mkdir(parents=True, exist_ok=True)

NASA_2024_FILE = (
    PROCESSED / "nasa_power_annual_2024_districts.csv"
)

# 2. Reuse the same Colombo location as before
df = pd.read_csv(NASA_2024_FILE)

colombo = df[df["district_name"] == "Colombo"]

if len(colombo) != 1:
    raise ValueError("Expected exactly one Colombo record")

latitude = float(colombo.iloc[0]["latitude"])
longitude = float(colombo.iloc[0]["longitude"])

# 3. Custom climatology API
URL = os.environ.get(
    "CARBON_NASA_POWER_API_URL",
    "https://power.larc.nasa.gov/api/temporal/monthly/point"
)

params = {
    "parameters": "T2M,ALLSKY_SFC_SW_DWN,PRECTOTCORR",
    "community": "RE",
    "longitude": longitude,
    "latitude": latitude,
    "start": 1991,
    "end": 2020,
    "format": "JSON"
}

print("=== NASA CLIMATOLOGY TEST ===")
print("District: Colombo")
print("Reference period: 1991-2020")
print("Latitude:", latitude)
print("Longitude:", longitude)

# 4. Request data
response = requests.get(
    URL,
    params=params,
    timeout=120
)

response.raise_for_status()
data = response.json()

# 5. Validate the response
parameters = data.get(
    "properties", {}
).get("parameter", {})

required = [
    "T2M",
    "ALLSKY_SFC_SW_DWN",
    "PRECTOTCORR"
]

for name in required:
    if name not in parameters:
        raise ValueError(f"Missing parameter: {name}")

# 6. Save original response
output = RAW / "nasa_monthly_colombo_1991_2020.json"

with open(output, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)


# 7. Display long-term monthly averages
print("\n=== NASA POWER 1991-2020 RESULTS ===")

metadata = data.get("parameters", {})

for name in required:

    values = parameters[name]

    unit = metadata.get(name, {}).get(
        "units", "Unknown"
    )

    print(f"\nParameter: {name}")
    print(f"Unit: {unit}")

    monthly_averages = []

    for month in range(1, 13):

        # Collect the same month across 30 years
        month_values = []

        for year in range(1991, 2021):

            key = f"{year}{month:02d}"

            value = values.get(key)

            if value is None:
                raise ValueError(
                    f"Missing data for {name}: {key}"
                )

            value = float(value)

            if value <= -900:
                raise ValueError(
                    f"Invalid data for {name}: {key}"
                )

            month_values.append(value)

        # Average the same month across 30 years
        average = sum(month_values) / len(month_values)

        monthly_averages.append(average)

        print(
            f"{month:02d}: {average:.3f} {unit}"
        )

    print(
        f"Monthly records validated: "
        f"{len(monthly_averages) * 30}"
    )

print("\nSUCCESS: 1991-2020 data processed!")
print("District: Colombo")
print("Reference period: 1991-2020")
print("Saved:", output)
print("Original district master unchanged.")
print(
    "NOTE: Monthly precipitation values must "
    "be converted using their reported units "
    "before calculating annual rainfall."
)

