"""
CARBON PLATFORM - DAY 16
STEP 5.3: AUTHENTICATED WORKFLOW API

LOCAL DEVELOPMENT PROTOTYPE ONLY

- Temporary server-side bearer tokens
- Role-based access checks
- Draft creation and editing
- Submission and review
- Audit history
- Atomic PostgreSQL transactions

Does NOT publish data to carbon.trees
or carbon.measurements.

NOT production-ready authentication.
"""

import os
import secrets

from datetime import datetime
from typing import Any, Literal

from dotenv import load_dotenv
import psycopg

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.encoders import jsonable_encoder

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from pydantic import (
    BaseModel,
    ValidationError
)

from app.advanced_validation import (
    readonly_cursor,
    DatabaseCheckUnavailable,
    validate_against_database
)

from app.workflow_service import (
    Actor,
    WorkflowError,
    PermissionDenied,
    InvalidTransition,
    SubmissionNotFound,
    SubmissionValidationFailed,
    create_draft,
    edit_draft,
    submit_draft,
    review_submission
)

load_dotenv(override=False)


# ==========================================
# 1. REQUEST SCHEMAS
# ==========================================

class DraftRequest(BaseModel):

    record_type: Literal[
        "tree",
        "measurement"
    ]

    payload: dict[str, Any]


class EditRequest(BaseModel):

    payload: dict[str, Any]


class ReviewRequest(BaseModel):

    decision: Literal[
        "approved",
        "rejected"
    ]

    reason: str | None = None


# ==========================================
# 2. SERVER-SIDE DEVELOPMENT IDENTITIES
# ==========================================

DEMO_IDENTITIES = (
    (
        "CARBON_FARMER_TOKEN",
        "demo_farmer",
        "farmer"
    ),
    (
        "CARBON_OFFICER_TOKEN",
        "demo_officer",
        "field_officer"
    ),
    (
        "CARBON_ADMIN_TOKEN",
        "demo_admin",
        "admin"
    ),
    (
        "CARBON_AUDITOR_TOKEN",
        "demo_auditor",
        "auditor"
    )
)

bearer = HTTPBearer(
    auto_error=False
)


def resolve_actor(token: str):

    configured = []

    for env_name, user_id, role in DEMO_IDENTITIES:

        secret = os.environ.get(
            env_name,
            ""
        )

        if len(secret) < 32:

            raise HTTPException(
                status_code=503,
                detail=(
                    "Development authentication "
                    "is not configured"
                )
            )

        configured.append(
            (secret, user_id, role)
        )

    values = [
        item[0]
        for item in configured
    ]

    if len(set(values)) != len(values):

        raise HTTPException(
            status_code=503,
            detail=(
                "Duplicate development tokens "
                "are not permitted"
            )
        )

    if not isinstance(token, str):

        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    for secret, user_id, role in configured:

        if secrets.compare_digest(
            token,
            secret
        ):

            return Actor(
                user_id=user_id,
                role=role
            )

    raise HTTPException(
        status_code=401,
        detail="Invalid authentication token",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )


def get_actor(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer
    )
):

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    return resolve_actor(
        credentials.credentials
    )


# ==========================================
# 3. DATABASE TRANSACTION HELPER
# ==========================================

def run_transaction(operation):

    database_url = os.environ.get(
        "CARBON_DATABASE_URL"
    )

    if not database_url:

        raise HTTPException(
            status_code=503,
            detail="Database is not configured"
        )

    try:

        with psycopg.connect(
            database_url,
            connect_timeout=5
        ) as connection:

            with connection.cursor() as cursor:

                result = operation(cursor)

                # The connection context
                # commits if no exception occurs
                # and rolls back on exceptions.

                return result

    except PermissionDenied as error:

        raise HTTPException(
            status_code=403,
            detail=str(error)
        ) from error

    except SubmissionNotFound as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except InvalidTransition as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error

    except SubmissionValidationFailed as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except WorkflowError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except psycopg.Error as error:

        raise HTTPException(
            status_code=503,
            detail="Database transaction failed"
        ) from error


# ==========================================
# 4. WORKFLOW ROUTER
# ==========================================

def build_workflow_router(
    tree_model,
    measurement_model
):

    router = APIRouter(
        prefix="/api/workflow",
        tags=["Add Data Workflow"]
    )

    # ======================================
    # VALIDATE DATA BEFORE STATE CHANGES
    # ======================================

    def submission_validator(
        record_type,
        payload,
        cursor
    ):

        model_class = (
            tree_model
            if record_type == "tree"
            else measurement_model
        )

        try:

            record = model_class.model_validate(
                payload
            )

        except ValidationError as error:

            return {
                "errors": [
                    (
                        ".".join(
                            map(str, item["loc"])
                        )
                        + ": "
                        + item["msg"]
                    )
                    for item in error.errors()
                ],
                "warnings": []
            }

        return validate_against_database(
            record_type,
            record,
            cursor
        )

    # ======================================
    # CREATE DRAFT
    # ======================================

    @router.post("/drafts")
    def api_create_draft(
        request: DraftRequest,
        actor: Actor = Depends(get_actor)
    ):

        return run_transaction(
            lambda cursor: create_draft(
                cursor,
                actor,
                request.record_type,
                request.payload
            )
        )

    # ======================================
    # EDIT DRAFT
    # ======================================

    @router.put("/drafts/{submission_id}")
    def api_edit_draft(
        submission_id: int,
        request: EditRequest,
        actor: Actor = Depends(get_actor)
    ):

        return run_transaction(
            lambda cursor: edit_draft(
                cursor,
                actor,
                submission_id,
                request.payload
            )
        )

    # ======================================
    # SUBMIT DRAFT
    # ======================================

    @router.post(
        "/drafts/{submission_id}/submit"
    )
    def api_submit_draft(
        submission_id: int,
        actor: Actor = Depends(get_actor)
    ):

        return run_transaction(
            lambda cursor: submit_draft(
                cursor,
                actor,
                submission_id,
                submission_validator
            )
        )

    # ======================================
    # APPROVE OR REJECT
    # ======================================

    @router.post(
        "/submissions/{submission_id}/review"
    )
    def api_review_submission(
        submission_id: int,
        request: ReviewRequest,
        actor: Actor = Depends(get_actor)
    ):

        return run_transaction(
            lambda cursor: review_submission(
                cursor,
                actor,
                submission_id,
                request.decision,
                submission_validator,
                reason=request.reason
            )
        )

    # ======================================
    # REVIEW QUEUE
    # ======================================

    @router.get("/review-queue")
    def api_review_queue(
        actor: Actor = Depends(get_actor)
    ):

        if actor.role not in (
            "field_officer",
            "admin"
        ):

            raise HTTPException(
                status_code=403,
                detail="Reviewer access required"
            )

        try:

            with readonly_cursor() as cursor:

                cursor.execute(
                    """
                    SELECT
                        submission_id,
                        record_type,
                        status,
                        created_by,
                        submitted_at
                    FROM carbon.add_data_submissions
                    WHERE status = 'submitted'
                    ORDER BY submitted_at DESC
                    LIMIT 100
                    """
                )

                rows = cursor.fetchall()

        except DatabaseCheckUnavailable as error:

            raise HTTPException(
                status_code=503,
                detail=str(error)
            ) from error

        return {
            "status": "ok",
            "items": jsonable_encoder([
                {
                    "submission_id": row[0],
                    "record_type": row[1],
                    "status": row[2],
                    "created_by": row[3],
                    "submitted_at": row[4]
                }
                for row in rows
            ])
        }

    # ======================================
    # SUBMISSION DETAILS AND AUDIT HISTORY
    # ======================================

    @router.get(
        "/submissions/{submission_id}"
    )
    def api_get_submission(
        submission_id: int,
        actor: Actor = Depends(get_actor)
    ):

        if submission_id <= 0:

            raise HTTPException(
                status_code=422,
                detail="Invalid submission ID"
            )

        try:

            with readonly_cursor() as cursor:

                cursor.execute(
                    """
                    SELECT
                        submission_id,
                        record_type,
                        payload,
                        status,
                        created_by,
                        submitted_at,
                        reviewed_by,
                        reviewed_at,
                        review_reason
                    FROM carbon.add_data_submissions
                    WHERE submission_id = %s
                    """,
                    (submission_id,)
                )

                record = cursor.fetchone()

                if record is None:

                    raise HTTPException(
                        status_code=404,
                        detail="Submission not found"
                    )

                is_owner = (
                    record[4] == actor.user_id
                )

                is_reviewer = (
                    actor.role in (
                        "field_officer",
                        "admin"
                    )
                )

                is_auditor = (
                    actor.role == "auditor"
                )

                # Only the creator may read
                # an unsubmitted draft.
                #
                # Submitted and reviewed
                # records are accessible
                # to reviewers and auditors.

                if not (
                    is_owner
                    or (
                        record[3] != "draft"
                        and (
                            is_reviewer
                            or is_auditor
                        )
                    )
                ):

                    raise HTTPException(
                        status_code=403,
                        detail="Access denied"
                    )

                cursor.execute(
                    """
                    SELECT
                        action,
                        actor_id,
                        actor_role,
                        previous_status,
                        new_status,
                        created_at
                    FROM carbon.add_data_audit_events
                    WHERE submission_id = %s
                    ORDER BY audit_id
                    """,
                    (submission_id,)
                )

                events = cursor.fetchall()

        except DatabaseCheckUnavailable as error:

            raise HTTPException(
                status_code=503,
                detail=str(error)
            ) from error

        return jsonable_encoder({
            "submission_id": record[0],
            "record_type": record[1],
            "payload": record[2],
            "status": record[3],
            "created_by": record[4],
            "submitted_at": record[5],
            "reviewed_by": record[6],
            "reviewed_at": record[7],
            "review_reason": record[8],
            "audit_events": [
                {
                    "action": event[0],
                    "actor_id": event[1],
                    "actor_role": event[2],
                    "previous_status": event[3],
                    "new_status": event[4],
                    "created_at": event[5]
                }
                for event in events
            ]
        })

    return router