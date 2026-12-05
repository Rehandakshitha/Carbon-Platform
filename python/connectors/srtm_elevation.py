
from pathlib import Path
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
import math
import os

from dotenv import load_dotenv
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==========================================
# DAY 8 - SRTM ELEVATION CONNECTOR
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=False)

CACHE_DIR = ROOT / "data" / "api_cache" / "elevation"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

API_URL = os.environ.get(
    "CARBON_ELEVATION_API_URL",
    "https://api.opentopodata.org/v1/srtm30m"
)

CACHE_DURATION = timedelta(days=7)


# ------------------------------------------
# 1. CREATE HTTP SESSION
# ------------------------------------------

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

    return session


# ------------------------------------------
# 2. FETCH ELEVATION
# ------------------------------------------

def fetch_srtm_elevation(
    latitude,
    longitude,
    refresh=False,
):

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    params = {
        "locations": f"{latitude:.6f},{longitude:.6f}",
        "interpolation": "bilinear",
    }

    # Create a unique cache filename.
    cache_key = sha256(
        json.dumps(params, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    cache_file = CACHE_DIR / f"{cache_key}.json"

    payload = None
    cache_hit = False

    # --------------------------------------
    # 3. CHECK CACHE
    # --------------------------------------

    if cache_file.exists() and not refresh:

        try:
            saved = json.loads(
                cache_file.read_text(encoding="utf-8")
            )

            fetched_at = datetime.fromisoformat(
                saved["fetched_at_utc"]
            )

            if (
                datetime.now(timezone.utc) - fetched_at
                < CACHE_DURATION
            ):
                payload = saved["payload"]
                cache_hit = True

        except (OSError, ValueError, KeyError, TypeError):
            print("Cache unavailable; fetching fresh data")

    # --------------------------------------
    # 4. REQUEST API
    # --------------------------------------

    if payload is None:

        print("Requesting SRTM elevation data...")

        with create_session() as session:
            response = session.get(
                API_URL,
                params=params,
                timeout=45,
            )

            response.raise_for_status()
            payload = response.json()

    # --------------------------------------
    # 5. VALIDATE API RESPONSE
    # --------------------------------------

    if not isinstance(payload, dict):
        raise ValueError("Invalid API response")

    if payload.get("status") != "OK":
        raise ValueError(
            f"API error: {payload.get('error')}"
        )

    results = payload.get("results")

    if not isinstance(results, list) or len(results) != 1:
        raise ValueError("Expected one elevation result")

    result = results[0]

    if result.get("dataset") != "srtm30m":
        raise ValueError("Unexpected elevation dataset")

    returned_location = result.get("location", {})

    returned_lat = returned_location.get("lat")
    returned_lon = returned_location.get("lng")

    if (
        not isinstance(returned_lat, (int, float))
        or not isinstance(returned_lon, (int, float))
        or abs(returned_lat - latitude) > 0.00001
        or abs(returned_lon - longitude) > 0.00001
    ):
        raise ValueError("Returned coordinates do not match")

    elevation = result.get("elevation")

    if elevation is None:
        raise ValueError(
            "Elevation is unavailable at this location"
        )

    if (
        not isinstance(elevation, (int, float))
        or not math.isfinite(elevation)
        or not -500 <= elevation <= 9000
    ):
        raise ValueError("Invalid elevation value")

    # --------------------------------------
    # 6. SAVE VALIDATED API RESPONSE
    # --------------------------------------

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

    # --------------------------------------
    # 7. RETURN STANDARDIZED DATA
    # --------------------------------------

    return {
        "latitude": latitude,
        "longitude": longitude,
        "elevation_m": float(elevation),
        "source": "Open Topo Data",
        "dataset": "SRTM 30m v3",
        "method": "bilinear_interpolation",
        "review_status": "provisional",
        "cache_hit": cache_hit,
    }


# ------------------------------------------
# 8. TEST THE CONNECTOR
# ------------------------------------------

if __name__ == "__main__":

    print("=== DAY 8: SRTM ELEVATION TEST ===")

    result = fetch_srtm_elevation(
        latitude=6.848237,
        longitude=80.028636,
    )

    print("\n=== ELEVATION RESULT ===")

    for key, value in result.items():
        print(f"{key}: {value}")

    print("\nSUCCESS: Elevation retrieval completed")
    print("PostgreSQL database unchanged")
