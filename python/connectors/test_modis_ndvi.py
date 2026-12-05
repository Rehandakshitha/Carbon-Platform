
import os
from pathlib import Path

from dotenv import load_dotenv
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==========================================
# DAY 8 - MODIS SATELLITE API TEST
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

BASE_URL = os.environ.get(
    "CARBON_MODIS_API_BASE_URL",
    "https://modis.ornl.gov/rst/api/v1"
)

PRODUCT = "MOD13Q1"

# Colombo representative test point
LATITUDE = 6.848237
LONGITUDE = 80.028636

YEAR = 2024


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
        HTTPAdapter(max_retries=retry)
    )

    session.headers.update({
        "Accept": "application/json"
    })

    return session


# ==========================================
# 2. REQUEST JSON FROM NASA
# ==========================================

def get_json(session, url, params=None):

    response = session.get(
        url,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# 3. CHECK AVAILABLE SATELLITE BANDS
# ==========================================

def main():

    print("=== DAY 8: MODIS NDVI API TEST ===")
    print("Product:", PRODUCT)
    print("Location: Colombo")
    print("Year:", YEAR)

    with create_session() as session:

        print("\n=== CHECKING AVAILABLE BANDS ===")

        bands = get_json(
            session,
            f"{BASE_URL}/{PRODUCT}/bands"
        )

        print("Response type:", type(bands).__name__)

        if isinstance(bands, list):
            print("Number of bands:", len(bands))

            for band in bands[:15]:
                print(band)

        elif isinstance(bands, dict):
            print("Response keys:", list(bands.keys()))

            for key, value in bands.items():
                if isinstance(value, list):
                    print(key, "count:", len(value))
                    print("Sample:", value[:10])
                else:
                    print(key, str(value)[:200])

        else:
            raise ValueError(
                "Unexpected band response format"
            )

        # ==================================
        # 4. CHECK SATELLITE DATES
        # ==================================

        print("\n=== CHECKING AVAILABLE DATES ===")

        dates_response = get_json(
            session,
            f"{BASE_URL}/{PRODUCT}/dates",
            params={
                "latitude": LATITUDE,
                "longitude": LONGITUDE
            }
        )

        if isinstance(dates_response, dict):
            print(
                "Response keys:",
                list(dates_response.keys())
            )

            dates = dates_response.get(
                "dates", []
            )

        elif isinstance(dates_response, list):
            dates = dates_response

        else:
            raise ValueError(
                "Unexpected date response format"
            )

        if not isinstance(dates, list):
            raise ValueError(
                "Date records are not a list"
            )

        print("Total available dates:", len(dates))

        # Match either the MODIS date format
        # A2024001 or a regular calendar date.
        year_dates = [
            item for item in dates
            if (
                f"A{YEAR}" in str(item)
                or f"{YEAR}-" in str(item)
            )
        ]

        print(
            f"\n=== {YEAR} AVAILABLE DATES ==="
        )

        print("Dates found:", len(year_dates))

        for item in year_dates[:10]:
            print(item)

        if not year_dates:
            print(
                "WARNING: No dates found for "
                "the requested year."
            )

    print("\nMODIS API discovery test completed.")
    print("No satellite measurements saved yet.")
    print("PostgreSQL database unchanged.")


if __name__ == "__main__":
    main()
