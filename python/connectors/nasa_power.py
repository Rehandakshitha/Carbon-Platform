
from pathlib import Path
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import calendar
import json
import math
import os

from dotenv import load_dotenv
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==========================================
# DAY 7 - NASA POWER API CONNECTOR
# Carbon Platform Project
# ==========================================


# ------------------------------------------
# 1. API CONFIGURATION
# ------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)

API_URL = os.environ.get(
    "CARBON_NASA_POWER_API_URL",
    "https://power.larc.nasa.gov/api/temporal/monthly/point"
)

CACHE_DIR = (
    PROJECT_ROOT / "data" / "api_cache" / "nasa_power"
)

CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Keep cached responses for 7 days.
CACHE_DURATION = timedelta(days=7)

# Environmental parameters requested from NASA.
PARAMETERS = [
    "T2M",                 # Air temperature
    "ALLSKY_SFC_SW_DWN",   # Solar radiation
    "PRECTOTCORR",         # Precipitation
]


# ------------------------------------------
# 2. CREATE HTTP SESSION WITH RETRIES
# ------------------------------------------

def create_session():

    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[
            429, 500, 502, 503, 504
        ],
        allowed_methods=["GET"],
    )

    adapter = HTTPAdapter(
        max_retries=retry_strategy
    )

    session.mount("https://", adapter)

    return session


# ------------------------------------------
# 3. FETCH MONTHLY NASA POWER DATA
# ------------------------------------------

def fetch_nasa_power_monthly(
    latitude,
    longitude,
    year=2024,
    refresh=False,
):

    # Validate geographical coordinates.
    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    if not isinstance(year, int) or year < 1981:
        raise ValueError("Invalid year")

    # Prepare API request parameters.
    params = {
        "parameters": ",".join(PARAMETERS),
        "community": "AG",
        "longitude": longitude,
        "latitude": latitude,
        "start": year,
        "end": year,
        "format": "JSON",
    }

    # --------------------------------------
    # 4. GENERATE CACHE KEY
    # --------------------------------------

    cache_key = sha256(
        json.dumps(
            params,
            sort_keys=True
        ).encode("utf-8")
    ).hexdigest()[:16]

    cache_file = (
        CACHE_DIR / f"{cache_key}.json"
    )

    cache_hit = False
    payload = None

    # --------------------------------------
    # 5. CHECK EXISTING CACHE
    # --------------------------------------

    if cache_file.exists() and not refresh:

        try:
            saved = json.loads(
                cache_file.read_text(
                    encoding="utf-8"
                )
            )

            fetched_at = datetime.fromisoformat(
                saved["fetched_at_utc"]
            )

            cache_age = (
                datetime.now(timezone.utc)
                - fetched_at
            )

            if cache_age < CACHE_DURATION:
                payload = saved["payload"]
                cache_hit = True

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
        ):
            print(
                "Cache unavailable. "
                "Requesting fresh data."
            )

    # --------------------------------------
    # 6. REQUEST NASA API
    # --------------------------------------

    if payload is None:

        print(
            "Requesting data from NASA POWER API..."
        )

        with create_session() as session:

            response = session.get(
                API_URL,
                params=params,
                timeout=60,
            )

            response.raise_for_status()

            payload = response.json()

    # --------------------------------------
    # 7. VALIDATE NASA RESPONSE
    # --------------------------------------

    data = (
        payload.get("properties", {})
        .get("parameter")
    )

    if not isinstance(data, dict):
        raise ValueError(
            "Unexpected NASA POWER response structure"
        )

    expected_months = [
        f"{year}{month:02d}"
        for month in range(1, 13)
    ]

    for parameter in PARAMETERS:

        monthly_values = data.get(parameter)

        if not isinstance(monthly_values, dict):
            raise ValueError(
                f"Missing parameter: {parameter}"
            )

        for month in expected_months:

            value = monthly_values.get(month)

            if (
                not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value <= -990
            ):
                raise ValueError(
                    f"Invalid value: "
                    f"{parameter} / {month}"
                )

    # --------------------------------------
    # 8. CHECK MEASUREMENT UNITS
    # --------------------------------------

    metadata = payload.get("parameters", {})

    expected_units = {
        "T2M": "C",
        "ALLSKY_SFC_SW_DWN": "MJ/m^2/day",
        "PRECTOTCORR": "mm/day",
    }

    for parameter, expected_unit in (
        expected_units.items()
    ):

        actual_unit = (
            metadata.get(parameter, {})
            .get("units")
        )

        if actual_unit != expected_unit:
            raise ValueError(
                f"Unexpected unit for {parameter}: "
                f"{actual_unit}"
            )

    # --------------------------------------
    # 9. SAVE VALIDATED RESPONSE IN CACHE
    # --------------------------------------

    if not cache_hit:

        cache_record = {
            "fetched_at_utc": (
                datetime.now(timezone.utc)
                .isoformat()
            ),
            "request_parameters": params,
            "payload": payload,
        }

        temporary_file = (
            cache_file.with_suffix(".tmp")
        )

        temporary_file.write_text(
            json.dumps(
                cache_record,
                indent=2
            ),
            encoding="utf-8",
        )

        temporary_file.replace(cache_file)

    # --------------------------------------
    # 10. TRANSFORM MONTHLY DATA
    # --------------------------------------

    records = []

    for month in expected_months:

        # Extract month number.
        month_number = int(month[-2:])

        # Determine the number of days.
        # Automatically handles leap years.
        days_in_month = calendar.monthrange(
            year,
            month_number
        )[1]

        # Original NASA values.
        temperature_c = data["T2M"][month]

        solar_mj = (
            data["ALLSKY_SFC_SW_DWN"][month]
        )

        rainfall_mm_day = (
            data["PRECTOTCORR"][month]
        )

        # ----------------------------------
        # UNIT CONVERSIONS
        # ----------------------------------

        # Convert solar radiation:
        # MJ/m²/day -> kWh/m²/day
        # 1 kWh = 3.6 MJ

        solar_kwh = solar_mj / 3.6

        # Convert precipitation:
        # mm/day -> mm/month

        rainfall_mm_month = (
            rainfall_mm_day * days_in_month
        )

        # Build a standardized record.
        record = {
            "year_month": month,

            "latitude": latitude,
            "longitude": longitude,

            "temperature_c": temperature_c,

            "solar_mj_m2_day": solar_mj,

            "solar_kwh_m2_day": round(
                solar_kwh, 3
            ),

            "precipitation_mm_day": (
                rainfall_mm_day
            ),

            "precipitation_mm_month": round(
                rainfall_mm_month, 2
            ),
        }

        records.append(record)

    # --------------------------------------
    # 11. PRINT VALIDATION RESULTS
    # --------------------------------------

    print(
        "Source:",
        "CACHE" if cache_hit else "NASA API"
    )

    print(
        "Months returned:",
        len(records)
    )

    print(
        "Original NASA units:",
        {
            key: metadata[key]["units"]
            for key in PARAMETERS
        }
    )

    print(
        "Converted units:",
        {
            "solar": "kWh/m²/day",
            "precipitation": "mm/month",
        }
    )

    return records


# ------------------------------------------
# 12. TEST THE CONNECTOR
# ------------------------------------------

if __name__ == "__main__":

    print(
        "=== DAY 7: NASA POWER CONNECTOR TEST ==="
    )

    # Colombo representative coordinates.
    records = fetch_nasa_power_monthly(
        latitude=6.848237,
        longitude=80.028636,
        year=2024,
    )

    print(
        "\n=== SAMPLE MONTHLY DATA ==="
    )

    for record in records[:3]:
        print(record)

    print(
        "\nNASA POWER connector test completed."
    )
