
from pathlib import Path
from datetime import datetime
from decimal import Decimal
import json
import os

import psycopg
from dotenv import load_dotenv
from psycopg.types.json import Jsonb

from jsonschema import (
    Draft202012Validator,
    FormatChecker
)


# ==========================================
# DAY 10 - THIRD-PARTY GHG INGESTION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env", override=False)

SCHEMA_FILE = (
    ROOT / "ghg" / "schemas"
    / "ghg_measurement_v1.schema.json"
)

DATA_FILE = (
    ROOT / "ghg" / "mock"
    / "ghg_mock_feed_v1.json"
)

DB_CONFIG = {
    "host": os.environ.get("CARBON_DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("CARBON_DB_PORT", "5433")),
    "dbname": os.environ.get(
        "CARBON_DB_NAME", "carbon_platform_dev"
    ),
    "user": os.environ.get("CARBON_DB_USER", "climate"),
    "password": os.environ.get(
        "CARBON_DB_PASSWORD"
    ),
    "connect_timeout": 10
}
DATABASE_URL = os.environ.get("CARBON_DATABASE_URL")


def connect_database():
    if DATABASE_URL:
        return psycopg.connect(
            DATABASE_URL,
            connect_timeout=10
        )
    return psycopg.connect(**DB_CONFIG)


# ==========================================
# 1. LOAD SCHEMA AND MOCK DATA
# ==========================================

def load_data():

    with SCHEMA_FILE.open(
        "r", encoding="utf-8"
    ) as file:
        schema = json.load(file)

    with DATA_FILE.open(
        "r", encoding="utf-8"
    ) as file:
        records = json.load(file)

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker()
    )

    if not isinstance(records, list):
        raise ValueError(
            "GHG feed must contain a JSON array"
        )

    if not records:
        raise ValueError(
            "GHG feed is empty"
        )

    seen_ids = set()

    for number, record in enumerate(
        records, start=1
    ):

        # Validate before connecting to
        # PostgreSQL.
        validator.validate(record)

        measurement_id = record["measurement_id"]

        if measurement_id in seen_ids:
            raise ValueError(
                f"Duplicate ID in input file: "
                f"{measurement_id}"
            )

        seen_ids.add(measurement_id)

        # This importer is for the mock
        # feed only.
        if (
            record["data_origin"] != "synthetic"
            or record["provider_id"]
            != "MOCK_GHG_PROVIDER"
        ):
            raise ValueError(
                f"Record {number} is not "
                "from the mock provider"
            )

        print(
            f"VALID: Record {number} - "
            f"{record['gas']} "
            f"{record['measurement_type']}"
        )

    return records


# ==========================================
# 2. INSERT ONE MEASUREMENT
# ==========================================

def insert_measurement(cursor, record):

    measured_at = datetime.fromisoformat(
        record["timestamp_utc"].replace(
            "Z", "+00:00"
        )
    )

    cursor.execute(
        """
        INSERT INTO carbon.third_party_ghg_measurements (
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
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s
        )
        ON CONFLICT (measurement_id)
        DO NOTHING
        RETURNING measurement_id
        """,
        (
            record["measurement_id"],
            record["provider_id"],
            record["data_origin"],
            record["site_id"],
            measured_at,
            record["gas"],
            record["measurement_type"],
            Decimal(str(record["value"])),
            record["unit"],
            record["method"],
            Decimal(str(record["uncertainty"])),
            record["instrument_id"],
            record["version"],
            Jsonb(record)
        )
    )

    inserted = cursor.fetchone()

    if inserted is not None:
        return "inserted"

    # The ID already exists.
    # Check that its stored source data
    # is identical rather than silently
    # accepting a conflicting record.

    cursor.execute(
        """
        SELECT source_payload
        FROM carbon.third_party_ghg_measurements
        WHERE measurement_id = %s
        """,
        (record["measurement_id"],)
    )

    existing = cursor.fetchone()

    if existing is None:
        raise RuntimeError(
            "Conflicting measurement disappeared"
        )

    if existing[0] != record:
        raise ValueError(
            "Existing measurement ID has "
            "different source data: "
            + record["measurement_id"]
        )

    return "duplicate"


# ==========================================
# 3. MAIN INGESTION PROCESS
# ==========================================

def main():

    print("=== DAY 10: GHG DATA INGESTION ===")

    print("\nLoading and validating feed...")

    records = load_data()

    print(
        "\nSchema validation: PASSED"
    )

    print(
        "Total valid records:",
        len(records)
    )

    if not DATABASE_URL and not DB_CONFIG["password"]:
        raise RuntimeError(
            "CARBON_DB_PASSWORD is not set. "
            "Load the PostgreSQL password "
            "in this PowerShell session."
        )

    inserted_count = 0
    duplicate_count = 0

    print("\nConnecting to PostgreSQL...")

    # All inserts are in one transaction.
    # A failure rolls back the batch.
    with connect_database() as conn:

        with conn.cursor() as cursor:

            print(
                "Database connection: SUCCESS"
            )

            print(
                "\n=== INSERTING MEASUREMENTS ==="
            )

            for record in records:

                status = insert_measurement(
                    cursor, record
                )

                if status == "inserted":

                    inserted_count += 1

                    print(
                        "INSERTED:",
                        record["gas"],
                        record["measurement_type"]
                    )

                else:

                    duplicate_count += 1

                    print(
                        "SKIPPED: Duplicate",
                        record["measurement_id"]
                    )

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM carbon.third_party_ghg_measurements
                WHERE provider_id = 'MOCK_GHG_PROVIDER'
                  AND data_origin = 'synthetic'
                """
            )

            total_stored = cursor.fetchone()[0]

    # At this point the transaction
    # has committed successfully.

    print("\n=== FINAL INGESTION REPORT ===")

    print("Input records:", len(records))
    print("New records inserted:", inserted_count)
    print("Duplicates skipped:", duplicate_count)
    print("Mock records in database:", total_stored)
    print("Validation: PASSED")
    print("Data origin: SYNTHETIC")

    print(
        "\nSUCCESS: Day 10 GHG ingestion completed"
    )


if __name__ == "__main__":
    main()
