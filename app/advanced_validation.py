"""
CARBON PLATFORM - DAY 16
STEP 4: ADVANCED DATA VALIDATION

Features:
- Verify foreign keys in PostgreSQL
- Detect possible database duplicates
- Check future dates
- Flag unusual measurements
- Validate CSV rows against existing data
- Report which database checks were performed

SECURITY:
- PostgreSQL transactions are read-only
- SQL uses parameterized queries
- No records are inserted or modified
- Local prototype only
- No production authentication
"""

import os
import math

from contextlib import contextmanager
from datetime import (
    date,
    datetime,
    timedelta,
    timezone
)
from typing import Any

import psycopg
from dotenv import load_dotenv

from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    UploadFile
)

from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError

load_dotenv(override=False)

from app.bulk_upload import (
    MAX_FILE_BYTES,
    parse_csv_content
)


# ==========================================
# 1. CUSTOM DATABASE ERROR
# ==========================================

class DatabaseCheckUnavailable(RuntimeError):
    pass


# ==========================================
# 2. READ-ONLY DATABASE CONNECTION
# ==========================================

@contextmanager
def readonly_cursor():

    connection_string = os.environ.get(
        "CARBON_DATABASE_URL"
    )

    if not connection_string:
        raise DatabaseCheckUnavailable(
            "CARBON_DATABASE_URL is not configured"
        )

    try:

        with psycopg.connect(
            connection_string,
            connect_timeout=5
        ) as connection:

            with connection.cursor() as cursor:

                # Prevent INSERT, UPDATE and DELETE
                # during database validation.

                cursor.execute(
                    "SET TRANSACTION READ ONLY"
                )

                yield cursor

    except psycopg.Error as error:

        raise DatabaseCheckUnavailable(
            "PostgreSQL validation checks "
            "could not be completed"
        ) from error


# ==========================================
# 3. SAFE DATABASE EXISTENCE CHECK
# ==========================================

def exists(cursor, query, parameters):

    cursor.execute(
        query,
        parameters
    )

    result = cursor.fetchone()

    return bool(
        result and result[0]
    )


# ==========================================
# 4. DATABASE VALIDATION
# ==========================================

def validate_against_database(
    record_type,
    record,
    cursor
):

    errors = []
    warnings = []

    duplicate_found = False
    duplicate_check_performed = False
    references_exist = True

    # ======================================
    # TREE REGISTRATION VALIDATION
    # ======================================

    if record_type == "tree":

        # Check whether the plot exists.

        plot_exists = exists(
            cursor,
            """
            SELECT EXISTS(
                SELECT 1
                FROM carbon.plots
                WHERE plot_id = %s
            )
            """,
            (record.plot_id,)
        )

        # Check whether the species exists.

        species_exists = exists(
            cursor,
            """
            SELECT EXISTS(
                SELECT 1
                FROM carbon.species
                WHERE species_id = %s
            )
            """,
            (record.species_id,)
        )

        references_exist = (
            plot_exists and species_exists
        )

        if not plot_exists:

            errors.append(
                f"Plot ID {record.plot_id} "
                "does not exist"
            )

        if not species_exists:

            errors.append(
                f"Species ID {record.species_id} "
                "does not exist"
            )

        # ----------------------------------
        # Check duplicate tree tags
        # ----------------------------------

        tag = (
            record.tree_tag.strip()
            if record.tree_tag
            else ""
        )

        if plot_exists and tag:

            duplicate_check_performed = True

            duplicate_found = exists(
                cursor,
                """
                SELECT EXISTS(
                    SELECT 1
                    FROM carbon.trees
                    WHERE plot_id = %s
                      AND lower(btrim(tree_tag)) =
                          lower(btrim(%s))
                )
                """,
                (
                    record.plot_id,
                    tag
                )
            )

            if duplicate_found:

                errors.append(
                    "A tree with this tag already "
                    "exists in the selected plot"
                )

        # ----------------------------------
        # Validate planting date
        # ----------------------------------

        if record.planted_on is not None:

            if record.planted_on > date.today():

                errors.append(
                    "Planting date cannot "
                    "be in the future"
                )

        # ----------------------------------
        # Validate approximate age
        # ----------------------------------

        age = record.approximate_age_years

        if age is not None:

            if not math.isfinite(age):

                errors.append(
                    "Tree age must be finite"
                )

            elif age > 200:

                warnings.append(
                    "Tree age exceeds the "
                    "provisional review threshold"
                )

        # ----------------------------------
        # Compare planting date with age
        # ----------------------------------

        if (
            record.planted_on is not None
            and age is not None
            and math.isfinite(age)
            and record.planted_on <= date.today()
        ):

            calendar_age = (
                date.today() - record.planted_on
            ).days / 365.25

            if abs(calendar_age - age) > 2:

                warnings.append(
                    "Planting date and approximate "
                    "age differ by more than 2 years"
                )

    # ======================================
    # TREE MEASUREMENT VALIDATION
    # ======================================

    elif record_type == "measurement":

        # Check whether the tree exists.

        tree_exists = exists(
            cursor,
            """
            SELECT EXISTS(
                SELECT 1
                FROM carbon.trees
                WHERE tree_id = %s
            )
            """,
            (record.tree_id,)
        )

        references_exist = tree_exists

        if not tree_exists:

            errors.append(
                f"Tree ID {record.tree_id} "
                "does not exist"
            )

        # ----------------------------------
        # Validate timestamp
        # ----------------------------------

        timestamp_has_timezone = (
            record.measured_at.utcoffset()
            is not None
        )

        if not timestamp_has_timezone:

            errors.append(
                "Measurement timestamp must "
                "include a timezone"
            )

        else:

            current_time = datetime.now(
                timezone.utc
            )

            maximum_allowed_time = (
                current_time
                + timedelta(minutes=10)
            )

            if (
                record.measured_at
                > maximum_allowed_time
            ):

                errors.append(
                    "Measurement timestamp "
                    "is in the future"
                )

        # ----------------------------------
        # Check duplicate measurement
        # ----------------------------------

        if (
            tree_exists
            and timestamp_has_timezone
        ):

            duplicate_check_performed = True

            duplicate_found = exists(
                cursor,
                """
                SELECT EXISTS(
                    SELECT 1
                    FROM carbon.measurements
                    WHERE tree_id = %s
                      AND measured_at = %s
                )
                """,
                (
                    record.tree_id,
                    record.measured_at
                )
            )

            if duplicate_found:

                errors.append(
                    "A measurement for this "
                    "tree and timestamp "
                    "already exists"
                )

        # ----------------------------------
        # Require at least one measurement
        # ----------------------------------

        if (
            record.dbh_cm is None
            and record.height_m is None
        ):

            errors.append(
                "At least DBH or height "
                "is required"
            )

        # ----------------------------------
        # Validate numeric values
        # ----------------------------------

        for name, value in (
            ("DBH", record.dbh_cm),
            ("Height", record.height_m)
        ):

            if (
                value is not None
                and not math.isfinite(value)
            ):

                errors.append(
                    f"{name} must be finite"
                )

        # ----------------------------------
        # Provisional biological warnings
        # ----------------------------------
        #
        # These are screening thresholds.
        # They are NOT approved
        # species-specific scientific limits.

        if (
            record.dbh_cm is not None
            and math.isfinite(record.dbh_cm)
            and record.dbh_cm > 400
        ):

            warnings.append(
                "Unusually large DBH; "
                "manual review recommended"
            )

        if (
            record.height_m is not None
            and math.isfinite(record.height_m)
            and record.height_m > 120
        ):

            warnings.append(
                "Unusually large tree height; "
                "manual review recommended"
            )

    else:

        raise ValueError(
            "Unsupported record type"
        )

    # ======================================
    # RETURN VALIDATION RESULTS
    # ======================================

    return {
        "errors": errors,
        "warnings": warnings,
        "references_exist": references_exist,
        "database_duplicate_found": duplicate_found,
        "database_duplicate_check_performed": (
            duplicate_check_performed
        )
    }


# ==========================================
# 5. PYDANTIC PAYLOAD VALIDATION
# ==========================================
#
# IMPORTANT FIX:
#
# We cannot write:
#
#     def endpoint(payload: tree_model):
#
# because tree_model is a variable, not
# a statically defined type annotation.
#
# Instead, FastAPI receives a JSON dict,
# and Pydantic validates it explicitly.
#
# This fixes the VS Code/Pylance error.


def validate_payload(payload, model_class):

    try:

        return model_class.model_validate(
            payload
        )

    except ValidationError as error:

        details = []

        for item in error.errors():

            details.append({
                "loc": [
                    "body",
                    *item["loc"]
                ],
                "msg": item["msg"],
                "type": item["type"]
            })

        raise HTTPException(
            status_code=422,
            detail=details
        ) from error


# ==========================================
# 6. FASTAPI ROUTER
# ==========================================

def build_advanced_router(
    tree_model,
    measurement_model
):

    router = APIRouter()

    # ======================================
    # COMMON RECORD VALIDATION
    # ======================================

    def check_record(
        record_type,
        payload
    ):

        try:

            with readonly_cursor() as cursor:

                result = validate_against_database(
                    record_type,
                    payload,
                    cursor
                )

        except DatabaseCheckUnavailable as error:

            raise HTTPException(
                status_code=503,
                detail=str(error)
            ) from error

        validation_status = (
            "DB_CHECKED_VALID"
            if not result["errors"]
            else "DB_CHECKED_INVALID"
        )

        return {
            "status": validation_status,
            "record_type": record_type,
            "data": jsonable_encoder(payload),
            **result,
            "database_checks_performed": True,
            "database_saved": False,
            "approval_status": "NOT_SUBMITTED",
            "production_ready": False
        }

    # ======================================
    # TREE VALIDATION ENDPOINT
    # ======================================

    @router.post("/api/validate/tree")
    def validate_tree(
        payload: dict[str, Any]
    ):

        validated = validate_payload(
            payload,
            tree_model
        )

        return check_record(
            "tree",
            validated
        )

    # ======================================
    # MEASUREMENT VALIDATION ENDPOINT
    # ======================================

    @router.post("/api/validate/measurement")
    def validate_measurement(
        payload: dict[str, Any]
    ):

        validated = validate_payload(
            payload,
            measurement_model
        )

        return check_record(
            "measurement",
            validated
        )

    # ======================================
    # CSV VALIDATION ENDPOINT
    # ======================================

    @router.post("/api/validate/csv")
    async def validate_csv(
        record_type: str = Form(...),
        file: UploadFile = File(...)
    ):

        # ----------------------------------
        # Validate record type
        # ----------------------------------

        if record_type not in (
            "tree",
            "measurement"
        ):

            raise HTTPException(
                status_code=400,
                detail="Invalid record type"
            )

        # ----------------------------------
        # Validate file extension
        # ----------------------------------

        filename = file.filename or ""

        if not filename.lower().endswith(".csv"):

            raise HTTPException(
                status_code=400,
                detail="Only CSV files are supported"
            )

        # ----------------------------------
        # Read file with size limit
        # ----------------------------------

        try:

            content = await file.read(
                MAX_FILE_BYTES + 1
            )

        finally:

            await file.close()

        if len(content) > MAX_FILE_BYTES:

            raise HTTPException(
                status_code=413,
                detail="CSV exceeds 1 MB"
            )

        # ----------------------------------
        # Select Pydantic model
        # ----------------------------------

        if record_type == "tree":

            model_class = tree_model

        else:

            model_class = measurement_model

        # ----------------------------------
        # First: structural CSV validation
        # ----------------------------------

        try:

            report = parse_csv_content(
                content,
                record_type,
                model_class
            )

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

        # ----------------------------------
        # Second: PostgreSQL validation
        # ----------------------------------

        checked_row_count = 0
        duplicate_check_count = 0

        try:

            with readonly_cursor() as cursor:

                for row in report["rows"]:

                    # Already invalid CSV rows
                    # must not be treated as
                    # database-validated records.

                    if row["status"] != "VALID_PREVIEW":
                        continue

                    payload = validate_payload(
                        row["data"],
                        model_class
                    )

                    check = validate_against_database(
                        record_type,
                        payload,
                        cursor
                    )

                    checked_row_count += 1

                    if check[
                        "database_duplicate_check_performed"
                    ]:

                        duplicate_check_count += 1

                    row["errors"] = check["errors"]

                    row["warnings"] = check["warnings"]

                    row["references_exist"] = (
                        check["references_exist"]
                    )

                    row["database_duplicate_found"] = (
                        check["database_duplicate_found"]
                    )

                    row[
                        "database_duplicate_check_performed"
                    ] = check[
                        "database_duplicate_check_performed"
                    ]

                    if check["errors"]:

                        row["status"] = "INVALID"

                    else:

                        row["status"] = "VALID_DB_CHECKED"

        except DatabaseCheckUnavailable as error:

            raise HTTPException(
                status_code=503,
                detail=str(error)
            ) from error

        # ==================================
        # 7. RECOUNT VALID AND INVALID ROWS
        # ==================================

        valid_rows = sum(
            row["status"] == "VALID_DB_CHECKED"
            for row in report["rows"]
        )

        invalid_rows = sum(
            row["status"] == "INVALID"
            for row in report["rows"]
        )

        report["valid_rows"] = valid_rows

        report["invalid_rows"] = invalid_rows

        # ==================================
        # 8. UPDATE REPORT STATUS
        # ==================================

        report["status"] = (
            "DB_CHECKED_VALID"
            if invalid_rows == 0
            else "DB_CHECKED_WITH_ERRORS"
        )

        report["database_connection_verified"] = True

        report["database_checks_performed"] = (
            checked_row_count > 0
        )

        report["database_rows_checked"] = (
            checked_row_count
        )

        # A duplicate query is not always
        # performed, e.g. if a plot ID
        # does not exist.
        #
        # We report this accurately.

        report["database_duplicates_checked"] = (
            duplicate_check_count > 0
        )

        report[
            "database_duplicate_checks_performed"
        ] = duplicate_check_count

        report["database_check_scope"] = (
            "STRUCTURALLY_VALID_ROWS_ONLY"
        )

        # True only when all rows passed
        # the required reference checks.

        report["foreign_keys_verified"] = (
            checked_row_count == report["total_rows"]
            and all(
                row.get("references_exist", False)
                for row in report["rows"]
            )
        )

        report["database_saved"] = False

        report["approval_status"] = (
            "NOT_SUBMITTED"
        )

        report["production_ready"] = False

        return report

    return router