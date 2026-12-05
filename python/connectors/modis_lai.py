
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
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
# DAY 8 - MODIS LAI CONNECTOR
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

RAW_DIR = ROOT / "data" / "raw" / "modis"
OUT_DIR = ROOT / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = os.environ.get(
    "CARBON_MODIS_API_BASE_URL",
    "https://modis.ornl.gov/rst/api/v1"
)

PRODUCT = "MOD15A2H"
LAI_BAND = "Lai_500m"
QC_BAND = "FparLai_QC"

LATITUDE = 6.848237
LONGITUDE = 80.028636
YEAR = 2024

LAI_SCALE = 0.1
BATCH_SIZE = 8

CSV_FILE = (
    OUT_DIR / "day8_modis_lai_colombo_2024.csv"
)

SUMMARY_FILE = (
    OUT_DIR / "day8_modis_lai_summary_2024.json"
)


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


def get_json(session, url, params=None):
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


def get_bands(session):
    payload = get_json(
        session,
        f"{BASE_URL}/{PRODUCT}/bands",
    )

    bands = payload.get("bands", [])

    if not isinstance(bands, list):
        raise ValueError("Invalid bands response")

    names = {
        item.get("band")
        for item in bands
        if isinstance(item, dict)
    }

    print("Available bands:", len(names))

    for required in (LAI_BAND, QC_BAND):
        if required not in names:
            raise ValueError(
                f"Required band not available: {required}"
            )

    for item in bands:
        if item.get("band") == LAI_BAND:
            print("LAI metadata:", item)
            if "scale_factor" in item:
                if not math.isclose(
                    float(item["scale_factor"]),
                    LAI_SCALE,
                ):
                    raise ValueError(
                        "Unexpected LAI scale factor"
                    )

    print("Required LAI and QC bands found")


def get_dates(session):
    payload = get_json(
        session,
        f"{BASE_URL}/{PRODUCT}/dates",
        {
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
        },
    )

    items = payload.get("dates", [])

    if not isinstance(items, list):
        raise ValueError("Invalid dates response")

    dates = {}

    for item in items:
        if not isinstance(item, dict):
            continue

        modis_date = item.get("modis_date")
        calendar_date = item.get("calendar_date")

        if (
            isinstance(modis_date, str)
            and isinstance(calendar_date, str)
            and modis_date.startswith(f"A{YEAR}")
            and calendar_date.startswith(f"{YEAR}-")
        ):
            dates[modis_date] = calendar_date

    dates = dict(sorted(dates.items()))

    if not dates:
        raise ValueError("No LAI dates found")

    return dates


def download_batch(session, dates, batch_number):
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "startDate": dates[0],
        "endDate": dates[-1],
        "kmAboveBelow": 1,
        "kmLeftRight": 1,
    }

    cache_file = (
        RAW_DIR
        / f"mod15a2h_colombo_{YEAR}_batch_"
          f"{batch_number:02d}.json"
    )

    payload = None

    if cache_file.exists():
        saved = json.loads(
            cache_file.read_text(encoding="utf-8")
        )

        if saved.get("request") == params:
            payload = saved.get("response")
            print("Using saved batch:", batch_number)

    if payload is None:
        print(
            f"Downloading batch {batch_number}: "
            f"{dates[0]} to {dates[-1]}"
        )

        payload = get_json(
            session,
            f"{BASE_URL}/{PRODUCT}/subset",
            params,
        )

        cache_file.write_text(
            json.dumps({
                "request": params,
                "response": payload,
            }),
            encoding="utf-8",
        )

    nrows = payload.get("nrows")
    ncols = payload.get("ncols")

    if (
        not isinstance(nrows, int)
        or not isinstance(ncols, int)
        or nrows < 1
        or ncols < 1
        or nrows % 2 == 0
        or ncols % 2 == 0
    ):
        raise ValueError(
            "Unexpected MODIS subset dimensions"
        )

    center = (nrows // 2) * ncols + ncols // 2

    print("Subset dimensions:", nrows, "x", ncols)

    subset = payload.get("subset", [])

    if not isinstance(subset, list):
        raise ValueError("Invalid subset response")

    results = {}

    for item in subset:
        if not isinstance(item, dict):
            continue

        band = item.get("band")
        date = item.get("modis_date")

        if (
            band not in (LAI_BAND, QC_BAND)
            or date not in dates
        ):
            continue

        values = item.get("data")

        if (
            not isinstance(values, list)
            or len(values) != nrows * ncols
        ):
            raise ValueError(
                f"Invalid raster data: {band}"
            )

        key = (date, band)

        if key in results:
            raise ValueError(
                f"Duplicate observation: {key}"
            )

        results[key] = values[center]

    for date in dates:
        for band in (LAI_BAND, QC_BAND):
            if (date, band) not in results:
                raise ValueError(
                    f"Missing {band} on {date}"
                )

    return results


def process_data(dates, measurements):
    records = []

    for date, calendar_date in dates.items():

        raw_lai = measurements[(date, LAI_BAND)]
        raw_qc = measurements[(date, QC_BAND)]

        # MOD15A2H valid raw LAI range: 0-100.
        # Values above 100 include fill categories.
        valid_lai = (
            isinstance(raw_lai, (int, float))
            and not isinstance(raw_lai, bool)
            and math.isfinite(raw_lai)
            and 0 <= raw_lai <= 100
        )

        lai = (
            round(raw_lai * LAI_SCALE, 3)
            if valid_lai
            else None
        )

        valid_qc = (
            isinstance(raw_qc, (int, float))
            and not isinstance(raw_qc, bool)
            and math.isfinite(raw_qc)
            and float(raw_qc).is_integer()
            and 0 <= raw_qc <= 254
        )

        modland = None
        dead_detector = None
        cloud_state = None
        algorithm_quality = None

        if valid_qc:
            qc = int(raw_qc)

            # Decode FparLai_QC bitfields.
            modland = qc & 1
            dead_detector = (qc >> 2) & 1
            cloud_state = (qc >> 3) & 3
            algorithm_quality = (qc >> 5) & 7

        # Conservative quality filter:
        # good overall quality, functioning
        # detector, clear sky and primary
        # retrieval algorithm (with or
        # without saturation).
        good_quality = (
            valid_lai
            and valid_qc
            and modland == 0
            and dead_detector == 0
            and cloud_state == 0
            and algorithm_quality in (0, 1)
        )

        quality_status = (
            "GOOD" if good_quality
            else "EXCLUDED"
        )

        records.append({
            "calendar_date": calendar_date,
            "modis_date": date,
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "lai_raw": raw_lai,
            "lai_scaled_unfiltered": lai,
            "qc_raw": raw_qc,
            "modland_qc": modland,
            "dead_detector": dead_detector,
            "cloud_state": cloud_state,
            "algorithm_quality": algorithm_quality,
            "quality_status": quality_status,
            "lai_good_quality": (
                lai if good_quality else None
            ),
            "source": "NASA MODIS MOD15A2H",
            "review_status": "provisional",
        })

    return records


def main():
    print("=== DAY 8: MODIS LAI EXTRACTION ===")
    print("Product:", PRODUCT)
    print("Location: Colombo test point")
    print("Year:", YEAR)

    with create_session() as session:
        print("\n=== VERIFYING BANDS ===")
        get_bands(session)

        print("\n=== CHECKING AVAILABLE DATES ===")
        dates = get_dates(session)
        date_keys = list(dates.keys())

        print("Dates found:", len(date_keys))

        measurements = {}

        for offset in range(0, len(date_keys), BATCH_SIZE):
            batch = date_keys[
                offset:offset + BATCH_SIZE
            ]

            batch_number = offset // BATCH_SIZE + 1

            values = download_batch(
                session,
                batch,
                batch_number,
            )

            measurements.update(values)

    records = process_data(dates, measurements)

    good_values = [
        row["lai_good_quality"]
        for row in records
        if row["lai_good_quality"] is not None
    ]

    counts = dict(Counter(
        row["quality_status"] for row in records
    ))

    mean_lai = (
        round(mean(good_values), 4)
        if good_values
        else None
    )

    with CSV_FILE.open(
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
        "lai_scale_factor": LAI_SCALE,
        "approximate_resolution_m": 500,
        "temporal_resolution": "8-day composite",
        "observations": len(records),
        "good_quality_observations": len(good_values),
        "quality_counts": counts,
        "mean_good_quality_lai": mean_lai,
        "quality_rule": (
            "MODLAND=0, dead_detector=0, "
            "cloud_state=0, SCF_QC in (0,1)"
        ),
        "limitation": (
            "Mean of available accepted observations "
            "at one coarse MODIS pixel, not a "
            "plot-level or time-weighted annual mean"
        ),
        "review_status": "provisional",
        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print("\n=== LAI EXTRACTION RESULTS ===")
    print("Observations:", len(records))
    print("Good-quality observations:", len(good_values))
    print("Quality counts:", counts)
    print("Mean good-quality LAI:", mean_lai)

    print("\n=== FIRST FIVE OBSERVATIONS ===")

    for row in records[:5]:
        print(
            row["calendar_date"],
            "LAI:", row["lai_scaled_unfiltered"],
            "Quality:", row["quality_status"],
        )

    print("\n=== FILES SAVED ===")
    print(CSV_FILE)
    print(SUMMARY_FILE)

    print("\nSUCCESS: MODIS LAI extraction completed")
    print("PostgreSQL database unchanged")


if __name__ == "__main__":
    main()
