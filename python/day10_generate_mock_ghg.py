
from pathlib import Path
from datetime import datetime, timezone
import json
import uuid

from jsonschema import (
    Draft202012Validator,
    FormatChecker
)


# ==========================================
# DAY 10 - MOCK THIRD-PARTY GHG FEED
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

SCHEMA_FILE = (
    ROOT / "ghg" / "schemas"
    / "ghg_measurement_v1.schema.json"
)

OUTPUT_DIR = ROOT / "ghg" / "mock"

OUTPUT_FILE = (
    OUTPUT_DIR / "ghg_mock_feed_v1.json"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================
# 1. LOAD JSON SCHEMA
# ==========================================

with SCHEMA_FILE.open(
    "r",
    encoding="utf-8"
) as file:

    schema = json.load(file)

Draft202012Validator.check_schema(schema)

validator = Draft202012Validator(
    schema,
    format_checker=FormatChecker()
)


# ==========================================
# 2. CREATE MOCK GHG MEASUREMENT
# ==========================================

def create_measurement(
    gas,
    measurement_type,
    value,
    unit,
    uncertainty,
    minute
):

    timestamp = (
        datetime(
            2026, 11, 18,
            8, minute,
            tzinfo=timezone.utc
        )
        .isoformat()
        .replace("+00:00", "Z")
    )

    # Stable IDs make the mock feed
    # repeatable across multiple runs.
    record_key = (
        f"mock-ghg-v1:"
        f"{gas}:{measurement_type}:"
        f"{timestamp}"
    )

    measurement_id = str(
        uuid.uuid5(
            uuid.NAMESPACE_URL,
            record_key
        )
    )

    return {
        "measurement_id": measurement_id,
        "provider_id": "MOCK_GHG_PROVIDER",
        "data_origin": "synthetic",
        "site_id": "MOCK_SITE_001",
        "timestamp_utc": timestamp,
        "gas": gas,
        "measurement_type": measurement_type,
        "value": value,
        "unit": unit,
        "method": "synthetic_test_instrument",
        "uncertainty": uncertainty,
        "instrument_id": "MOCK_ANALYZER_001",
        "version": "1.0"
    }


# ==========================================
# 3. GENERATE SIX TEST RECORDS
# ==========================================

records = [

    create_measurement(
        "CO2",
        "concentration",
        420.5,
        "ppm",
        2.5,
        0
    ),

    create_measurement(
        "CH4",
        "concentration",
        1920.0,
        "ppb",
        10.0,
        5
    ),

    create_measurement(
        "N2O",
        "concentration",
        335.0,
        "ppb",
        3.0,
        10
    ),

    create_measurement(
        "CO2",
        "flux",
        0.75,
        "umol/m2/s",
        0.05,
        15
    ),

    create_measurement(
        "CH4",
        "flux",
        0.02,
        "umol/m2/s",
        0.005,
        20
    ),

    create_measurement(
        "N2O",
        "flux",
        0.004,
        "umol/m2/s",
        0.001,
        25
    )
]


# ==========================================
# 4. VALIDATE EVERY RECORD
# ==========================================

print("=== DAY 10: MOCK GHG FEED ===")

for index, record in enumerate(
    records,
    start=1
):

    validator.validate(record)

    print(
        f"Record {index}: "
        f"{record['gas']} | "
        f"{record['measurement_type']} | "
        f"{record['value']} "
        f"{record['unit']} | VALID"
    )


# ==========================================
# 5. CHECK DUPLICATE IDS
# ==========================================

ids = [
    record["measurement_id"]
    for record in records
]

if len(ids) != len(set(ids)):
    raise ValueError(
        "Duplicate measurement IDs detected"
    )


# ==========================================
# 6. SAVE MOCK DATA
# ==========================================

with OUTPUT_FILE.open(
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        records,
        file,
        indent=2,
        ensure_ascii=False
    )


# ==========================================
# 7. FINAL REPORT
# ==========================================

print("\n=== FINAL REPORT ===")

print("Generated records:", len(records))
print("Unique measurement IDs:", len(set(ids)))
print("Schema validation: PASSED")
print("Duplicate ID check: PASSED")
print("Data origin: SYNTHETIC")
print("Output file:", OUTPUT_FILE)

print(
    "\nSUCCESS: Mock GHG feed created"
)
