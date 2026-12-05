
from pathlib import Path
from copy import deepcopy
import json
import uuid

import psycopg
from psycopg.errors import CheckViolation

from day10_ingest_ghg import (
    DB_CONFIG,
    DATABASE_URL,
    connect_database,
    insert_measurement,
)


# ==========================================
# DAY 10 - GHG DATABASE INTEGRITY TESTS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    ROOT / "ghg" / "mock"
    / "ghg_mock_feed_v1.json"
)


# ==========================================
# 1. LOAD EXISTING TEST RECORD
# ==========================================

with DATA_FILE.open(
    "r", encoding="utf-8"
) as file:
    records = json.load(file)

original = records[0]

measurement_id = original["measurement_id"]

if not DATABASE_URL and not DB_CONFIG["password"]:
    raise RuntimeError(
        "CARBON_DB_PASSWORD is not loaded"
    )


# ==========================================
# 2. CAPTURE DATABASE STATE
# ==========================================

def get_database_state():

    with connect_database() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM carbon.third_party_ghg_measurements
                """
            )

            total = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT source_payload
                FROM carbon.third_party_ghg_measurements
                WHERE measurement_id = %s
                """,
                (measurement_id,)
            )

            row = cursor.fetchone()

            if row is None:
                raise RuntimeError(
                    "Original test record not found"
                )

            return total, row[0]


before_count, before_payload = (
    get_database_state()
)

print("=== DAY 10: DATABASE INTEGRITY TESTS ===")
print("Records before testing:", before_count)


# ==========================================
# TEST 1 - CONFLICTING MEASUREMENT ID
# ==========================================

print("\nTEST 1: Conflicting measurement ID")

conflicting = deepcopy(original)

# Keep the same ID, but change its value.
conflicting["value"] = (
    original["value"] + 10
)

test1_passed = False

try:
    with connect_database() as conn:
        with conn.cursor() as cursor:

            insert_measurement(
                cursor,
                conflicting
            )

            raise AssertionError(
                "Conflicting record was not rejected"
            )

except ValueError as error:

    if (
        "Existing measurement ID has "
        "different source data"
    ) in str(error):

        test1_passed = True

        print("RESULT: REJECTED - PASS")
        print("Original record protected")

    else:
        raise


# ==========================================
# TEST 2 - DATABASE UNIT CONSTRAINT
# ==========================================

print("\nTEST 2: Invalid concentration unit")

test2_passed = False

try:
    with connect_database() as conn:
        with conn.cursor() as cursor:

            # Attempt to copy an existing
            # record using a new ID and
            # an invalid concentration unit.

            cursor.execute(
                """
                INSERT INTO
                carbon.third_party_ghg_measurements (
                    measurement_id,
                    provider_id,
                    data_origin,
                    site_id,
                    measured_at,
                    gas,
                    measurement_type,
                    value,
                    unit,
                    method,
                    uncertainty,
                    instrument_id,
                    provider_version,
                    source_payload
                )
                SELECT
                    %s,
                    provider_id,
                    data_origin,
                    site_id,
                    measured_at,
                    gas,
                    measurement_type,
                    value,
                    'kg',
                    method,
                    uncertainty,
                    instrument_id,
                    provider_version,
                    source_payload
                FROM
                    carbon.third_party_ghg_measurements
                WHERE measurement_id = %s
                """,
                (
                    uuid.uuid4(),
                    measurement_id,
                )
            )

            raise AssertionError(
                "Invalid unit was accepted"
            )

except CheckViolation as error:

    if (
        error.diag.constraint_name
        == "ghg_unit_check"
    ):

        test2_passed = True

        print("RESULT: REJECTED - PASS")
        print("Database unit constraint worked")

    else:
        raise


# ==========================================
# 3. VERIFY DATABASE REMAINS UNCHANGED
# ==========================================

after_count, after_payload = (
    get_database_state()
)

print("\n=== DATABASE VERIFICATION ===")

print("Records before:", before_count)
print("Records after:", after_count)

database_unchanged = (
    before_count == after_count
    and before_payload == after_payload
)

if database_unchanged:
    print("Database integrity: PASSED")
else:
    print("Database integrity: FAILED")


# ==========================================
# 4. FINAL REPORT
# ==========================================

passed = sum([
    test1_passed,
    test2_passed,
    database_unchanged,
])

print("\n=== FINAL TEST REPORT ===")
print("Checks completed:", 3)
print("Checks passed:", passed)
print("Checks failed:", 3 - passed)

if passed == 3:
    print(
        "\nSUCCESS: All database integrity "
        "checks PASSED"
    )
else:
    raise SystemExit(
        "FAILED: Database integrity "
        "checks did not all pass"
    )
