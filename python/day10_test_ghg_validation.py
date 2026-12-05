
from pathlib import Path
from copy import deepcopy
import json

from jsonschema import (
    Draft202012Validator,
    FormatChecker
)


# ==========================================
# DAY 10 - GHG DATA VALIDATION TESTS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

SCHEMA_FILE = (
    ROOT / "ghg" / "schemas"
    / "ghg_measurement_v1.schema.json"
)

DATA_FILE = (
    ROOT / "ghg" / "mock"
    / "ghg_mock_feed_v1.json"
)


# ==========================================
# 1. LOAD SCHEMA AND DATA
# ==========================================

with SCHEMA_FILE.open(
    "r",
    encoding="utf-8"
) as file:
    schema = json.load(file)

with DATA_FILE.open(
    "r",
    encoding="utf-8"
) as file:
    records = json.load(file)

Draft202012Validator.check_schema(schema)

validator = Draft202012Validator(
    schema,
    format_checker=FormatChecker()
)

# Use the first concentration record.
original = deepcopy(records[0])


# ==========================================
# 2. CREATE INVALID TEST RECORDS
# ==========================================

tests = []

# TEST 1: Invalid gas
record = deepcopy(original)
record["gas"] = "O2"
tests.append(("Invalid gas", record))

# TEST 2: Incorrect unit
record = deepcopy(original)
record["unit"] = "kg"
tests.append(("Incorrect unit", record))

# TEST 3: Negative concentration
record = deepcopy(original)
record["value"] = -50
tests.append(("Negative concentration", record))

# TEST 4: Missing required field
record = deepcopy(original)
del record["instrument_id"]
tests.append(("Missing instrument ID", record))

# TEST 5: Negative uncertainty
record = deepcopy(original)
record["uncertainty"] = -2.5
tests.append(("Negative uncertainty", record))

# TEST 6: Invalid timestamp
record = deepcopy(original)
record["timestamp_utc"] = "not-a-dateZ"
tests.append(("Invalid timestamp", record))


# ==========================================
# 3. RUN NEGATIVE TESTS
# ==========================================

print("=== DAY 10: INVALID GHG DATA TESTS ===")

passed = 0
failed = 0

for number, (name, record) in enumerate(
    tests, start=1
):

    errors = list(
        validator.iter_errors(record)
    )

    if errors:

        print(f"\nTest {number}: {name}")
        print("RESULT: REJECTED - PASS")
        print("Reason:", errors[0].message)

        passed += 1

    else:

        print(f"\nTest {number}: {name}")
        print("RESULT: ACCEPTED - FAIL")

        failed += 1


# ==========================================
# 4. TEST VALID NEGATIVE FLUX
# ==========================================

negative_flux = deepcopy(records[3])

negative_flux["value"] = -0.25

flux_errors = list(
    validator.iter_errors(negative_flux)
)

print("\nTest 7: Negative flux")

if not flux_errors:
    print("RESULT: ACCEPTED - PASS")
    passed += 1
else:
    print("RESULT: REJECTED - FAIL")
    failed += 1


# ==========================================
# 5. FINAL REPORT
# ==========================================

print("\n=== FINAL VALIDATION REPORT ===")

print("Tests run:", passed + failed)
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print(
        "\nSUCCESS: All GHG validation tests PASSED"
    )
else:
    raise SystemExit(
        "FAILED: Some GHG validation tests failed"
    )

print(
    "Original mock feed: NOT MODIFIED"
)

print(
    "PostgreSQL database: NOT MODIFIED"
)
