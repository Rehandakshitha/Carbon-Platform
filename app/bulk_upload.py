
"""
CARBON PLATFORM - DAY 16
STEP 3: CSV BULK UPLOAD

Supports:
- Tree registration CSV
- Measurement CSV
- Per-row validation
- Duplicate detection within uploaded CSV
- Clear validation reports

Restrictions:
- Preview only
- No PostgreSQL writes
- No database duplicate checking yet
- No role/approval permissions yet
"""

import csv
import io
import math
from datetime import timezone
from pathlib import Path

from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile
)
from fastapi.encoders import jsonable_encoder
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError


MAX_FILE_BYTES = 1024 * 1024
MAX_ROWS = 500

TEMPLATES = Jinja2Templates(
    directory=str(
        Path(__file__).resolve().parent
        / "templates"
    )
)

FIELDS = {
    "tree": {
        "plot_id",
        "species_id",
        "tree_tag",
        "planted_on",
        "approximate_age_years"
    },
    "measurement": {
        "tree_id",
        "measured_at",
        "dbh_cm",
        "height_m",
        "collected_by",
        "notes"
    }
}

REQUIRED_COLUMNS = {
    "tree": {"plot_id", "species_id"},
    "measurement": {"tree_id", "measured_at"}
}


def parse_csv_content(
    raw_bytes,
    record_type,
    model_class
):
    if record_type not in FIELDS:
        raise ValueError(
            "record_type must be tree or measurement"
        )

    if len(raw_bytes) > MAX_FILE_BYTES:
        raise ValueError(
            "CSV exceeds the 1 MB size limit"
        )

    try:
        content = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(
            "CSV must use UTF-8 encoding"
        )

    reader = csv.DictReader(
        io.StringIO(content, newline=""),
        restkey="__extra_values__",
        strict=True
    )

    headers = reader.fieldnames

    if not headers:
        raise ValueError("CSV header is missing")

    if any(
        name is None
        or not name
        or name != name.strip()
        for name in headers
    ):
        raise ValueError(
            "CSV contains invalid column names"
        )

    if len(headers) != len(set(headers)):
        raise ValueError(
            "CSV contains duplicate column names"
        )

    missing = REQUIRED_COLUMNS[
        record_type
    ] - set(headers)

    if missing:
        raise ValueError(
            "Required columns missing: "
            + ", ".join(sorted(missing))
        )

    unknown = set(headers) - FIELDS[record_type]

    if unknown:
        raise ValueError(
            "Unknown columns: "
            + ", ".join(sorted(unknown))
        )

    results = []
    seen = set()

    valid_count = 0
    invalid_count = 0

    try:
        for row in reader:

            # CSV line number. This also handles
            # records containing multiline fields.
            row_number = reader.line_num

            if not any(
                isinstance(value, str)
                and value.strip()
                for value in row.values()
            ):
                continue

            if len(results) >= MAX_ROWS:
                raise ValueError(
                    "CSV exceeds the 500-row limit"
                )

            errors = []

            if "__extra_values__" in row:
                errors.append(
                    "Row has more values than headers"
                )

            cleaned = {}

            for name in headers:

                value = row.get(name)

                if value is None:
                    continue

                value = value.strip()

                if value:
                    cleaned[name] = value

            validated = None

            try:
                validated = model_class(
                    **cleaned
                )
            except ValidationError as error:

                for item in error.errors():

                    field_name = ".".join(
                        str(part)
                        for part in item["loc"]
                    )

                    errors.append(
                        f"{field_name}: {item['msg']}"
                    )

            if validated is not None:

                if record_type == "tree":

                    age = (
                        validated.approximate_age_years
                    )

                    if (
                        age is not None
                        and not math.isfinite(age)
                    ):
                        errors.append(
                            "Approximate age must be finite"
                        )

                    # A nonempty tree tag should not
                    # be repeated in the same plot.
                    tag = validated.tree_tag

                    duplicate_key = (
                        validated.plot_id,
                        tag.strip().casefold()
                    ) if tag and tag.strip() else None

                else:

                    if (
                        validated.measured_at.utcoffset()
                        is None
                    ):
                        errors.append(
                            "Measurement timestamp must "
                            "include a timezone"
                        )

                    if (
                        validated.dbh_cm is None
                        and validated.height_m is None
                    ):
                        errors.append(
                            "At least DBH or height "
                            "must be supplied"
                        )

                    for name in ("dbh_cm", "height_m"):

                        value = getattr(
                            validated,
                            name
                        )

                        if (
                            value is not None
                            and not math.isfinite(value)
                        ):
                            errors.append(
                                f"{name} must be finite"
                            )

                    duplicate_key = (
                        validated.tree_id,
                        validated.measured_at.astimezone(
                            timezone.utc
                        ).isoformat()
                    ) if (
                        validated.measured_at.utcoffset()
                        is not None
                    ) else None

                if (
                    duplicate_key is not None
                    and duplicate_key in seen
                ):
                    errors.append(
                        "Possible duplicate within "
                        "uploaded CSV"
                    )

            if errors:

                invalid_count += 1

                results.append({
                    "row_number": row_number,
                    "status": "INVALID",
                    "errors": errors
                })

            else:

                valid_count += 1

                if duplicate_key is not None:
                    seen.add(duplicate_key)

                results.append({
                    "row_number": row_number,
                    "status": "VALID_PREVIEW",
                    "data": jsonable_encoder(
                        validated
                    )
                })

    except csv.Error as error:
        raise ValueError(
            f"Malformed CSV: {error}"
        )

    if not results:
        raise ValueError(
            "CSV contains no data rows"
        )

    return {
        "status": (
            "VALIDATED_PREVIEW_ONLY"
            if invalid_count == 0
            else "VALIDATION_ERRORS_FOUND"
        ),
        "record_type": record_type,
        "total_rows": len(results),
        "valid_rows": valid_count,
        "invalid_rows": invalid_count,
        "rows": results,
        "database_saved": False,
        "foreign_keys_verified": False,
        "database_duplicates_checked": False,
        "approval_status": "NOT_SUBMITTED",
        "production_ready": False
    }


def build_upload_router(
    tree_model,
    measurement_model
):

    router = APIRouter()

    @router.get(
        "/upload",
        response_class=HTMLResponse
    )
    def upload_page(request: Request):

        return TEMPLATES.TemplateResponse(
            request=request,
            name="upload_csv.html",
            context={}
        )

    @router.post("/api/preview/csv")
    async def preview_csv(
        record_type: str = Form(...),
        file: UploadFile = File(...)
    ):

        if record_type not in (
            "tree",
            "measurement"
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid record type"
            )

        filename = file.filename or ""

        if not filename.lower().endswith(".csv"):
            raise HTTPException(
                status_code=400,
                detail="Only .csv files are supported"
            )

        try:
            raw_bytes = await file.read(
                MAX_FILE_BYTES + 1
            )
        finally:
            await file.close()

        if len(raw_bytes) > MAX_FILE_BYTES:
            raise HTTPException(
                status_code=413,
                detail="CSV exceeds 1 MB"
            )

        model_class = (
            tree_model
            if record_type == "tree"
            else measurement_model
        )

        try:
            return parse_csv_content(
                raw_bytes,
                record_type,
                model_class
            )

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

    return router
