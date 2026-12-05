
from pathlib import Path
from datetime import datetime, timezone, timedelta, date
from collections import defaultdict
from hashlib import sha256
from statistics import mean
import calendar
import json
import math
import os

from dotenv import load_dotenv
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ---------------------------------------
# 1. CONFIGURATION
# ---------------------------------------

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

API_URL = os.environ.get(
    "CARBON_OPEN_METEO_API_URL",
    "https://archive-api.open-meteo.com/v1/archive"
)
CACHE_DIR = ROOT / "data" / "api_cache" / "open_meteo"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

CACHE_DURATION = timedelta(days=7)

DAILY_VARIABLES = [
    "temperature_2m_mean",
    "precipitation_sum",
    "shortwave_radiation_sum",
]


# ---------------------------------------
# 2. HTTP SESSION WITH RETRIES
# ---------------------------------------

def create_session():
    session = requests.Session()

    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry)
    )

    return session


# ---------------------------------------
# 3. FETCH HISTORICAL WEATHER
# ---------------------------------------

def fetch_open_meteo_monthly(
    latitude,
    longitude,
    year=2024,
    refresh=False,
):

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": f"{year}-01-01",
        "end_date": f"{year}-12-31",
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": "Asia/Colombo",
        "models": "era5",
    }

    # Create a unique cache filename.
    cache_key = sha256(
        json.dumps(params, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    cache_file = CACHE_DIR / f"{cache_key}.json"

    payload = None
    cache_hit = False

    # -----------------------------------
    # 4. CHECK CACHE
    # -----------------------------------

    if cache_file.exists() and not refresh:
        saved = json.loads(
            cache_file.read_text(encoding="utf-8")
        )

        fetched_at = datetime.fromisoformat(
            saved["fetched_at_utc"]
        )

        if datetime.now(timezone.utc) - fetched_at < CACHE_DURATION:
            payload = saved["payload"]
            cache_hit = True

    if payload is None:
        print("Requesting data from Open-Meteo API...")

        with create_session() as session:
            response = session.get(
                API_URL,
                params=params,
                timeout=60,
            )
            response.raise_for_status()
            payload = response.json()

    # -----------------------------------
    # 5. VALIDATE RESPONSE STRUCTURE
    # -----------------------------------

    daily = payload.get("daily")
    units = payload.get("daily_units", {})

    if not isinstance(daily, dict):
        raise ValueError("Missing Open-Meteo daily data")

    expected_units = {
        "temperature_2m_mean": "°C",
        "precipitation_sum": "mm",
        "shortwave_radiation_sum": "MJ/m²",
    }

    for parameter, expected_unit in expected_units.items():
        if units.get(parameter) != expected_unit:
            raise ValueError(
                f"Unexpected unit for {parameter}: "
                f"{units.get(parameter)}"
            )

    times = daily.get("time")

    if not isinstance(times, list):
        raise ValueError("Missing daily timestamps")

    expected_days = (
        date(year + 1, 1, 1) - date(year, 1, 1)
    ).days

    if len(times) != expected_days:
        raise ValueError(
            f"Expected {expected_days} daily records, "
            f"received {len(times)}"
        )

    for parameter in DAILY_VARIABLES:
        values = daily.get(parameter)

        if not isinstance(values, list):
            raise ValueError(f"Missing variable: {parameter}")

        if len(values) != expected_days:
            raise ValueError(
                f"Incorrect record count: {parameter}"
            )

        if any(
            not isinstance(v, (int, float))
            or not math.isfinite(v)
            for v in values
        ):
            raise ValueError(
                f"Invalid values for {parameter}"
            )

    expected_dates = [
        date(year, month, day).isoformat()
        for month in range(1, 13)
        for day in range(
            1, calendar.monthrange(year, month)[1] + 1
        )
    ]

    if times != expected_dates:
        raise ValueError("Missing, repeated or unordered dates")

    if any(v < 0 for v in daily["precipitation_sum"]):
        raise ValueError("Negative precipitation")

    if any(v < 0 for v in daily["shortwave_radiation_sum"]):
        raise ValueError("Negative solar radiation")

    # Cache only after successful validation.
    if not cache_hit:
        cache_record = {
            "fetched_at_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "request_parameters": params,
            "payload": payload,
        }

        temporary_file = cache_file.with_suffix(".tmp")

        temporary_file.write_text(
            json.dumps(cache_record, indent=2),
            encoding="utf-8",
        )

        temporary_file.replace(cache_file)

    # -----------------------------------
    # 6. AGGREGATE DAILY DATA BY MONTH
    # -----------------------------------

    grouped = defaultdict(
        lambda: {
            "temperature": [],
            "rainfall": [],
            "solar": [],
        }
    )

    for i, day in enumerate(times):
        month = day[:7]

        grouped[month]["temperature"].append(
            daily["temperature_2m_mean"][i]
        )
        grouped[month]["rainfall"].append(
            daily["precipitation_sum"][i]
        )
        grouped[month]["solar"].append(
            daily["shortwave_radiation_sum"][i]
        )

    records = []

    for month, values in sorted(grouped.items()):
        records.append({
            "year_month": month.replace("-", ""),
            "latitude": latitude,
            "longitude": longitude,

            "temperature_c": round(
                mean(values["temperature"]), 3
            ),

            # Daily mean solar energy.
            # Convert MJ to kWh.
            "solar_kwh_m2_day": round(
                mean(values["solar"]) / 3.6, 3
            ),

            # Sum daily precipitation amounts.
            "precipitation_mm_month": round(
                sum(values["rainfall"]), 2
            ),
        })

    print("Source:", "CACHE" if cache_hit else "Open-Meteo API")
    print("Daily observations:", len(times))
    print("Monthly records:", len(records))
    print("Model: ERA5")

    return records


# ---------------------------------------
# 7. TEST THE CONNECTOR
# ---------------------------------------

if __name__ == "__main__":

    print("=== DAY 7: OPEN-METEO CONNECTOR TEST ===")

    records = fetch_open_meteo_monthly(
        latitude=6.848237,
        longitude=80.028636,
        year=2024,
    )

    print("\n=== SAMPLE MONTHLY DATA ===")

    for record in records[:3]:
        print(record)

    print("\nOpen-Meteo connector test completed.")
