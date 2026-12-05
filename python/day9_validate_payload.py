
from pathlib import Path
from copy import deepcopy
import json
import math

from jsonschema import (
    Draft202012Validator,
    FormatChecker,
)


# ==========================================
# DAY 9 - SENSOR PAYLOAD VALIDATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

SCHEMA_FILE = (
    ROOT / "iot" / "schemas"
    / "sensor_payload_v1.schema.json"
)

SAMPLE_FILE = (
    ROOT / "iot" / "samples"
    / "sensor_reading_valid.json"
)


def reject_nonstandard_number(value):
    raise ValueError(
        f"Invalid JSON numeric constant: {value}"
    )


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(path)

    with path.open("r", encoding="utf-8") as file:
        return json.load(
            file,
            parse_constant=reject_nonstandard_number,
        )


def validate_payload(validator, payload):
    errors = sorted(
        validator.iter_errors(payload),
        key=lambda error: str(error.path),
    )

    return errors


def main():

    print("=== DAY 9: SENSOR PAYLOAD VALIDATION ===")

    schema = load_json(SCHEMA_FILE)
    payload = load_json(SAMPLE_FILE)

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    # --------------------------------------
    # TEST 1: VALID SENSOR MESSAGE
    # --------------------------------------

    print("\n=== TEST 1: VALID PAYLOAD ===")

    errors = validate_payload(
        validator,
        payload,
    )

    if errors:
        for error in errors:
            print("ERROR:", error.message)

        raise ValueError(
            "Expected sample payload to be valid"
        )

    print("PASS: Payload follows the schema")
    print("Device:", payload["device_id"])
    print("Timestamp:", payload["timestamp_utc"])
    print("Measurements:", payload["measurements"])

    # --------------------------------------
    # TEST 2: INVALID HUMIDITY
    # --------------------------------------

    print("\n=== TEST 2: INVALID HUMIDITY ===")

    invalid = deepcopy(payload)

    invalid["measurements"]["humidity_pct"] = 150

    errors = validate_payload(
        validator,
        invalid,
    )

    if not errors:
        raise ValueError(
            "Validator failed to reject humidity"
        )

    print("PASS: Invalid humidity was rejected")

    for error in errors:
        print("Reason:", error.message)

    # --------------------------------------
    # TEST 3: INVALID DEVICE ID
    # --------------------------------------

    print("\n=== TEST 3: INVALID DEVICE ID ===")

    invalid = deepcopy(payload)
    invalid["device_id"] = "UNKNOWN_DEVICE"

    errors = validate_payload(
        validator,
        invalid,
    )

    if not errors:
        raise ValueError(
            "Validator failed to reject device ID"
        )

    print("PASS: Invalid device ID was rejected")

    # --------------------------------------
    # TEST 4: INVALID TIMESTAMP
    # --------------------------------------

    print("\n=== TEST 4: INVALID TIMESTAMP ===")

    invalid = deepcopy(payload)
    invalid["timestamp_utc"] = "not-a-date"

    errors = validate_payload(
        validator,
        invalid,
    )

    if not errors:
        raise ValueError(
            "Validator failed to reject timestamp"
        )

    print("PASS: Invalid timestamp was rejected")

    print("\n=== FINAL RESULT ===")
    print("Schema: VALID")
    print("Valid payload: ACCEPTED")
    print("Invalid test payloads: REJECTED")
    print("PostgreSQL database unchanged")

    print("\nSUCCESS: Day 9 Step 2 completed")


if __name__ == "__main__":
    main()
