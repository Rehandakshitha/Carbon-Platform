"""
CARBON PLATFORM - DAY 16
STEP 5.2: APPROVAL WORKFLOW SERVICE

Features:
- Create drafts
- Edit drafts
- Submit records for review
- Approve or reject submissions
- Record audit events
- Enforce valid state transitions
- Prevent self-approval

IMPORTANT:
This is an INTERNAL workflow service.

Actor identities must come from trusted
server-side authentication in Step 6.

Do not pass user-supplied roles directly
from browser requests.

Approved submissions remain in staging.
No records are inserted into carbon.trees
or carbon.measurements by this service.

Database transactions must be managed
by the calling application.
"""

import json

from dataclasses import dataclass

from psycopg.types.json import Jsonb


VALID_RECORD_TYPES = {
    "tree",
    "measurement"
}

WRITER_ROLES = {
    "farmer",
    "field_officer",
    "admin"
}

REVIEWER_ROLES = {
    "field_officer",
    "admin"
}

ALL_ROLES = WRITER_ROLES | {
    "auditor"
}


# ==========================================
# 1. WORKFLOW ERRORS
# ==========================================

class WorkflowError(Exception):
    pass


class PermissionDenied(WorkflowError):
    pass


class InvalidTransition(WorkflowError):
    pass


class SubmissionNotFound(WorkflowError):
    pass


class SubmissionValidationFailed(WorkflowError):
    pass


# ==========================================
# 2. ACTOR CONTEXT
# ==========================================

@dataclass(frozen=True)
class Actor:
    user_id: str
    role: str


def check_actor(actor):

    if not isinstance(actor, Actor):
        raise PermissionDenied(
            "Trusted actor context is required"
        )

    if (
        not isinstance(actor.user_id, str)
        or not actor.user_id.strip()
    ):
        raise PermissionDenied(
            "Actor ID is required"
        )

    if actor.role not in ALL_ROLES:
        raise PermissionDenied(
            "Unknown actor role"
        )


def require_role(actor, allowed_roles):

    check_actor(actor)

    if actor.role not in allowed_roles:
        raise PermissionDenied(
            "Actor role is not authorized "
            "for this action"
        )


# ==========================================
# 3. VALIDATE STAGED PAYLOAD
# ==========================================

def check_payload(record_type, payload):

    if record_type not in VALID_RECORD_TYPES:
        raise SubmissionValidationFailed(
            "Unsupported record type"
        )

    if not isinstance(payload, dict):
        raise SubmissionValidationFailed(
            "Payload must be a JSON object"
        )

    # Drafts may be incomplete.
    # Full data validation occurs on submit.

    try:
        encoded = json.dumps(
            payload,
            allow_nan=False
        )

    except (TypeError, ValueError) as error:
        raise SubmissionValidationFailed(
            "Payload is not valid JSON"
        ) from error

    if len(encoded.encode("utf-8")) > 65536:
        raise SubmissionValidationFailed(
            "Payload exceeds 64 KB"
        )


# ==========================================
# 4. AUDIT EVENT
# ==========================================

def write_audit(
    cursor,
    submission_id,
    action,
    actor,
    previous_status,
    new_status,
    details=None
):

    cursor.execute(
        """
        INSERT INTO carbon.add_data_audit_events (
            submission_id,
            action,
            actor_id,
            actor_role,
            previous_status,
            new_status,
            event_details
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            submission_id,
            action,
            actor.user_id,
            actor.role,
            previous_status,
            new_status,
            Jsonb(details or {})
        )
    )


# ==========================================
# 5. LOAD AND LOCK SUBMISSION
# ==========================================

def lock_submission(cursor, submission_id):

    if (
        isinstance(submission_id, bool)
        or not isinstance(submission_id, int)
        or submission_id <= 0
    ):
        raise SubmissionValidationFailed(
            "Invalid submission ID"
        )

    cursor.execute(
        """
        SELECT
            submission_id,
            record_type,
            payload,
            status,
            created_by
        FROM carbon.add_data_submissions
        WHERE submission_id = %s
        FOR UPDATE
        """,
        (submission_id,)
    )

    row = cursor.fetchone()

    if row is None:
        raise SubmissionNotFound(
            "Submission does not exist"
        )

    return {
        "submission_id": row[0],
        "record_type": row[1],
        "payload": row[2],
        "status": row[3],
        "created_by": row[4]
    }


# ==========================================
# 6. CREATE DRAFT
# ==========================================

def create_draft(
    cursor,
    actor,
    record_type,
    payload
):

    require_role(actor, WRITER_ROLES)

    check_payload(
        record_type,
        payload
    )

    cursor.execute(
        """
        INSERT INTO carbon.add_data_submissions (
            record_type,
            payload,
            status,
            created_by
        )
        VALUES (%s, %s, 'draft', %s)
        RETURNING submission_id
        """,
        (
            record_type,
            Jsonb(payload),
            actor.user_id
        )
    )

    row = cursor.fetchone()

    if row is None:
        raise WorkflowError(
            "Draft creation failed"
        )

    submission_id = row[0]

    write_audit(
        cursor=cursor,
        submission_id=submission_id,
        action="created",
        actor=actor,
        previous_status=None,
        new_status="draft"
    )

    return {
        "submission_id": submission_id,
        "status": "draft",
        "created_by": actor.user_id,
        "record_type": record_type
    }


# ==========================================
# 7. EDIT DRAFT
# ==========================================

def edit_draft(
    cursor,
    actor,
    submission_id,
    payload
):

    require_role(actor, WRITER_ROLES)

    submission = lock_submission(
        cursor,
        submission_id
    )

    if submission["created_by"] != actor.user_id:
        raise PermissionDenied(
            "Only the draft owner can edit it"
        )

    if submission["status"] != "draft":
        raise InvalidTransition(
            "Only draft submissions can be edited"
        )

    check_payload(
        submission["record_type"],
        payload
    )

    cursor.execute(
        """
        UPDATE carbon.add_data_submissions
        SET
            payload = %s,
            updated_at = NOW()
        WHERE submission_id = %s
        """,
        (
            Jsonb(payload),
            submission_id
        )
    )

    write_audit(
        cursor=cursor,
        submission_id=submission_id,
        action="edited",
        actor=actor,
        previous_status="draft",
        new_status="draft"
    )

    return {
        "submission_id": submission_id,
        "status": "draft",
        "updated": True
    }


# ==========================================
# 8. SCIENTIFIC / DATABASE VALIDATION
# ==========================================

def run_submission_validation(
    submission,
    cursor,
    validator
):

    if not callable(validator):
        raise SubmissionValidationFailed(
            "Submission validator is required"
        )

    result = validator(
        submission["record_type"],
        submission["payload"],
        cursor
    )

    if (
        not isinstance(result, dict)
        or not isinstance(
            result.get("errors"),
            list
        )
    ):
        raise SubmissionValidationFailed(
            "Validator returned an invalid result"
        )

    if result["errors"]:
        raise SubmissionValidationFailed(
            "Submission validation failed: "
            + "; ".join(
                str(error)
                for error in result["errors"]
            )
        )

    return result


# ==========================================
# 9. SUBMIT DRAFT FOR REVIEW
# ==========================================

def submit_draft(
    cursor,
    actor,
    submission_id,
    validator
):

    require_role(actor, WRITER_ROLES)

    submission = lock_submission(
        cursor,
        submission_id
    )

    if submission["created_by"] != actor.user_id:
        raise PermissionDenied(
            "Only the creator can submit this draft"
        )

    if submission["status"] != "draft":
        raise InvalidTransition(
            "Only draft records can be submitted"
        )

    validation = run_submission_validation(
        submission,
        cursor,
        validator
    )

    cursor.execute(
        """
        UPDATE carbon.add_data_submissions
        SET
            status = 'submitted',
            submitted_at = NOW(),
            updated_at = NOW()
        WHERE submission_id = %s
        """,
        (submission_id,)
    )

    write_audit(
        cursor=cursor,
        submission_id=submission_id,
        action="submitted",
        actor=actor,
        previous_status="draft",
        new_status="submitted",
        details={
            "warnings": validation.get(
                "warnings",
                []
            )
        }
    )

    return {
        "submission_id": submission_id,
        "status": "submitted",
        "submitted_by": actor.user_id
    }


# ==========================================
# 10. APPROVE OR REJECT SUBMISSION
# ==========================================

def review_submission(
    cursor,
    actor,
    submission_id,
    decision,
    validator,
    reason=None
):

    require_role(
        actor,
        REVIEWER_ROLES
    )

    if decision not in (
        "approved",
        "rejected"
    ):
        raise InvalidTransition(
            "Decision must be approved or rejected"
        )

    submission = lock_submission(
        cursor,
        submission_id
    )

    if submission["status"] != "submitted":
        raise InvalidTransition(
            "Only submitted records can be reviewed"
        )

    # Separation of duties:
    # a reviewer cannot approve or reject
    # their own submission.

    if submission["created_by"] == actor.user_id:
        raise PermissionDenied(
            "Self-review is not permitted"
        )

    if reason is not None and not isinstance(
        reason,
        str
    ):
        raise SubmissionValidationFailed(
            "Review reason must be text"
        )

    clean_reason = (
        reason.strip()
        if reason is not None
        else None
    )

    if decision == "rejected" and not clean_reason:
        raise SubmissionValidationFailed(
            "Rejection requires a reason"
        )

    # Revalidate immediately before approval.
    # This helps catch changed/missing
    # references since submission.

    if decision == "approved":

        run_submission_validation(
            submission,
            cursor,
            validator
        )

    cursor.execute(
        """
        UPDATE carbon.add_data_submissions
        SET
            status = %s,
            reviewed_by = %s,
            reviewed_at = NOW(),
            review_reason = %s,
            updated_at = NOW()
        WHERE submission_id = %s
        """,
        (
            decision,
            actor.user_id,
            clean_reason,
            submission_id
        )
    )

    write_audit(
        cursor=cursor,
        submission_id=submission_id,
        action=decision,
        actor=actor,
        previous_status="submitted",
        new_status=decision,
        details={
            "reason": clean_reason
        }
    )

    return {
        "submission_id": submission_id,
        "status": decision,
        "reviewed_by": actor.user_id,
        "reason": clean_reason,
        "published_to_tree_registry": False
    }


# ==========================================
# END OF WORKFLOW SERVICE
# ==========================================