
from pathlib import Path
from datetime import datetime, timezone
from statistics import mean
import csv
import json
import math
import os

from dotenv import load_dotenv
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==========================================
# DAY 8 - MODIS NDVI EXTRACTION CONNECTOR
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

RAW_DIR = ROOT / "data" / "raw" / "modis"
OUTPUT_DIR = ROOT / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = os.environ.get(
    "CARBON_MODIS_API_BASE_URL",
    "https://modis.ornl.gov/rst/api/v1"
)
PRODUCT = "MOD13Q1"

NDVI_BAND = "250m_16_days_NDVI"
QUALITY_BAND = "250m_16_days_pixel_reliability"

LATITUDE = 6.848237
LONGITUDE = 80.028636
YEAR = 2024

NDVI_SCALE = 0.0001

CSV_OUTPUT = (
    OUTPUT_DIR / "day8_modis_ndvi_colombo_2024.csv"
)

JSON_OUTPUT = (
    OUTPUT_DIR / "day8_modis_ndvi_summary_2024.json"
)


# ==========================================
# 1. CREATE REQUEST SESSION
# ==========================================

def create_session():

    session = requests.Session()

    retry = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry),
    )

    session.headers.update({
        "Accept": "application/json"
    })

    return session


def request_json(session, url, params=None):

    response = session.get(
        url,
        params=params,
        timeout=120,
    )

    response.raise_for_status()

    payload = response.json()

    if not isinstance(payload, dict):
        raise ValueError("Unexpected API response")

    return payload


# ==========================================
# 2. GET AVAILABLE 2024 DATES
# ==========================================

def get_available_dates(session):

    payload = request_json(
        session,
        f"{BASE_URL}/{PRODUCT}/dates",
        {
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
        },
    )

    date_items = payload.get("dates", [])

    if not isinstance(date_items, list):
        raise ValueError("Invalid date response")

    dates = {}

    for item in date_items:

        if not isinstance(item, dict):
            continue

        modis_date = item.get("modis_date")
        calendar_date = item.get("calendar_date")

        if (
            isinstance(modis_date, str)
            and modis_date.startswith(f"A{YEAR}")
            and isinstance(calendar_date, str)
            and calendar_date.startswith(f"{YEAR}-")
        ):
            dates[modis_date] = calendar_date

    dates = dict(sorted(dates.items()))

    if not dates:
        raise ValueError(
            f"No MODIS dates found for {YEAR}"
        )

    return dates


# ==========================================
# 3. DOWNLOAD ONE BATCH
# ==========================================

def download_batch(session, batch_dates, batch_number):

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "startDate": batch_dates[0],
        "endDate": batch_dates[-1],
        "kmAboveBelow": 1,
        "kmLeftRight": 1,
    }

    print(
        f"\nDownloading batch {batch_number}: "
        f"{batch_dates[0]} to {batch_dates[-1]}"
    )

    payload = request_json(
        session,
        f"{BASE_URL}/{PRODUCT}/subset",
        params,
    )

    nrows = payload.get("nrows")
    ncols = payload.get("ncols")

    if (
        not isinstance(nrows, int)
        or not isinstance(ncols, int)
        or nrows <= 0
        or ncols <= 0
        or nrows % 2 == 0
        or ncols % 2 == 0
    ):
        raise ValueError(
            "Unexpected MODIS subset dimensions"
        )

    # The request is centered on our test point.
    # Select the middle raster pixel, not an
    # average of the surrounding 1 km subset.
    center_index = (nrows // 2) * ncols + (ncols // 2)

    subset = payload.get("subset")

    if not isinstance(subset, list):
        raise ValueError("Missing MODIS subset")

    print("Subset dimensions:", nrows, "x", ncols)

    # Store only the two bands that we need.
    selected = {}

    for item in subset:

        if not isinstance(item, dict):
            continue

        band = item.get("band")
        modis_date = item.get("modis_date")

        if (
            band not in (NDVI_BAND, QUALITY_BAND)
            or modis_date not in batch_dates
        ):
            continue

        values = item.get("data")

        if (
            not isinstance(values, list)
            or len(values) != nrows * ncols
        ):
            raise ValueError(
                f"Invalid pixel array: {band}"
            )

        key = (modis_date, band)

        if key in selected:
            raise ValueError(
                f"Duplicate MODIS record: {key}"
            )

        selected[key] = values[center_index]

    # Require both NDVI and quality information
    # for every requested observation date.
    for modis_date in batch_dates:

        for band in (NDVI_BAND, QUALITY_BAND):

            if (modis_date, band) not in selected:
                raise ValueError(
                    f"Missing {band} for {modis_date}"
                )

    # Save the original response for traceability.
    raw_output = (
        RAW_DIR /
        f"mod13q1_colombo_{YEAR}_batch_{batch_number}.json"
    )

    raw_output.write_text(
        json.dumps(payload),
        encoding="utf-8",
    )

    return selected


# ==========================================
# 4. APPLY NDVI SCALE AND QUALITY RULES
# ==========================================

def process_observations(dates, selected):

    quality_labels = {
        -1: "NO_DATA",
        0: "GOOD",
        1: "MARGINAL",
        2: "SNOW_ICE",
        3: "CLOUDY",
    }

    records = []

    for modis_date, calendar_date in dates.items():

        raw_ndvi = selected[
            (modis_date, NDVI_BAND)
        ]

        raw_quality = selected[
            (modis_date, QUALITY_BAND)
        ]

        # Validate the published MOD13Q1
        # NDVI raw-value range.
        ndvi_valid = (
            isinstance(raw_ndvi, (int, float))
            and not isinstance(raw_ndvi, bool)
            and math.isfinite(raw_ndvi)
            and -2000 <= raw_ndvi <= 10000
        )

        scaled_ndvi = (
            round(raw_ndvi * NDVI_SCALE, 4)
            if ndvi_valid
            else None
        )

        # Validate the quality indicator.
        if raw_quality in quality_labels:
            quality_label = quality_labels[
                raw_quality
            ]
        else:
            quality_label = "UNKNOWN"

        # Strict quality filtering:
        # use only QA=0 observations.
        good_ndvi = (
            scaled_ndvi
            if ndvi_valid and raw_quality == 0
            else None
        )

        record = {
            "calendar_date": calendar_date,
            "modis_date": modis_date,
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "ndvi_raw": raw_ndvi,
            "ndvi_scaled_unfiltered": scaled_ndvi,
            "pixel_reliability": raw_quality,
            "quality_label": quality_label,
            "ndvi_good_quality": good_ndvi,
            "source": "NASA MODIS MOD13Q1",
            "review_status": "provisional",
        }

        records.append(record)

    return records


# ==========================================
# 5. MAIN EXECUTION
# ==========================================

def main():

    print("=== DAY 8: MODIS NDVI EXTRACTION ===")
    print("Product:", PRODUCT)
    print("Location: Colombo test point")
    print("Year:", YEAR)

    with create_session() as session:

        dates = get_available_dates(session)

        print("\n2024 dates found:", len(dates))

        date_keys = list(dates.keys())

        selected = {}

        # NASA limits subsets to 10 dates.
        # Eight dates per request gives
        # three batches for 23 observations.
        for offset in range(0, len(date_keys), 8):

            batch_dates = date_keys[offset:offset + 8]

            batch_number = offset // 8 + 1

            batch_values = download_batch(
                session,
                batch_dates,
                batch_number,
            )

            selected.update(batch_values)

    # Convert and quality-filter observations.
    records = process_observations(dates, selected)

    if len(records) != len(dates):
        raise ValueError(
            "Incomplete NDVI time series"
        )

    good_values = [
        row["ndvi_good_quality"]
        for row in records
        if row["ndvi_good_quality"] is not None
    ]

    quality_counts = {}

    for row in records:

        label = row["quality_label"]

        quality_counts[label] = (
            quality_counts.get(label, 0) + 1
        )

    annual_mean = (
        round(mean(good_values), 4)
        if good_values
        else None
    )

    # ======================================
    # 6. SAVE OBSERVATIONS
    # ======================================

    with CSV_OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys()),
        )

        writer.writeheader()
        writer.writerows(records)

    summary = {
        "location": "Colombo_Test_Point",
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "year": YEAR,
        "product": PRODUCT,
        "source": "NASA ORNL DAAC MODIS",
        "spatial_resolution": "approximately 250 m",
        "temporal_resolution": "16-day composite",
        "observations": len(records),
        "good_quality_observations": len(good_values),
        "quality_counts": quality_counts,
        "mean_good_quality_ndvi": annual_mean,
        "mean_description": (
            "Arithmetic mean of available QA=0 "
            "16-day NDVI observations, not a "
            "time-weighted annual mean."
        ),
        "lai": None,
        "quality_rule": (
            "Only pixel reliability 0 is "
            "included in the NDVI summary."
        ),
        "spatial_limitation": (
            "One MODIS pixel at a test point; "
            "not a plot-wide or district average."
        ),
        "review_status": "provisional",
        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    JSON_OUTPUT.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    # ======================================
    # 7. DISPLAY RESULTS
    # ======================================

    print("\n=== NDVI EXTRACTION RESULTS ===")
    print("Observations:", len(records))
    print("Good-quality observations:", len(good_values))
    print("Quality counts:", quality_counts)

    print(
        "Mean good-quality NDVI:",
        annual_mean
    )

    print("\n=== FIRST FIVE OBSERVATIONS ===")

    for row in records[:5]:

        print(
            row["calendar_date"],
            "NDVI:", row["ndvi_scaled_unfiltered"],
            "Quality:", row["quality_label"],
        )

    print("\n=== FILES SAVED ===")
    print(CSV_OUTPUT)
    print(JSON_OUTPUT)

    print("\nSUCCESS: MODIS NDVI extraction completed")
    print("LAI: Not collected yet")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
