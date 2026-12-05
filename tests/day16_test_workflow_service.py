import unittest

from unittest.mock import MagicMock

from app.workflow_service import (
    Actor,
    PermissionDenied,
    InvalidTransition,
    SubmissionNotFound,
    SubmissionValidationFailed,
    create_draft,
    edit_draft,
    submit_draft,
    review_submission,
    lock_submission
)


FARMER = Actor(
    user_id="farmer_001",
    role="farmer"
)

OTHER_FARMER = Actor(
    user_id="farmer_002",
    role="farmer"
)

OFFICER = Actor(
    user_id="officer_001",
    role="field_officer"
)

ADMIN = Actor(
    user_id="admin_001",
    role="admin"
)

AUDITOR = Actor(
    user_id="auditor_001",
    role="auditor"
)


def make_cursor(*responses):

    cursor = MagicMock()

    cursor.fetchone.side_effect = list(
        responses
    )

    return cursor


def submission_row(
    status="draft",
    created_by="farmer_001"
):

    return (
        101,
        "tree",
        {
            "plot_id": 1,
            "species_id": 2
        },
        status,
        created_by
    )


def valid_validator(
    record_type,
    payload,
    cursor
):

    return {
        "errors": [],
        "warnings": []
    }


def invalid_validator(
    record_type,
    payload,
    cursor
):

    return {
        "errors": [
            "Plot ID does not exist"
        ]
    }


class TestWorkflowService(unittest.TestCase):

    def test_create_draft(self):

        cursor = make_cursor((101,))

        result = create_draft(
            cursor,
            FARMER,
            "tree",
            {"plot_id": 1}
        )

        self.assertEqual(
            result["status"],
            "draft"
        )

        self.assertEqual(
            result["submission_id"],
            101
        )

        # Submission insert + audit insert
        self.assertEqual(
            cursor.execute.call_count,
            2
        )

    def test_auditor_cannot_create(self):

        cursor = make_cursor()

        with self.assertRaises(
            PermissionDenied
        ):
            create_draft(
                cursor,
                AUDITOR,
                "tree",
                {}
            )

        cursor.execute.assert_not_called()

    def test_invalid_record_type(self):

        cursor = make_cursor()

        with self.assertRaises(
            SubmissionValidationFailed
        ):
            create_draft(
                cursor,
                FARMER,
                "unknown",
                {}
            )

    def test_invalid_payload(self):

        cursor = make_cursor()

        with self.assertRaises(
            SubmissionValidationFailed
        ):
            create_draft(
                cursor,
                FARMER,
                "tree",
                ["not", "an", "object"]
            )

    def test_edit_draft(self):

        cursor = make_cursor(
            submission_row()
        )

        result = edit_draft(
            cursor,
            FARMER,
            101,
            {"plot_id": 2}
        )

        self.assertTrue(
            result["updated"]
        )

        # Lock + update + audit
        self.assertEqual(
            cursor.execute.call_count,
            3
        )

    def test_other_user_cannot_edit(self):

        cursor = make_cursor(
            submission_row()
        )

        with self.assertRaises(
            PermissionDenied
        ):
            edit_draft(
                cursor,
                OTHER_FARMER,
                101,
                {}
            )

    def test_submitted_record_cannot_be_edited(self):

        cursor = make_cursor(
            submission_row(
                status="submitted"
            )
        )

        with self.assertRaises(
            InvalidTransition
        ):
            edit_draft(
                cursor,
                FARMER,
                101,
                {}
            )

    def test_submit_valid_draft(self):

        cursor = make_cursor(
            submission_row()
        )

        result = submit_draft(
            cursor,
            FARMER,
            101,
            valid_validator
        )

        self.assertEqual(
            result["status"],
            "submitted"
        )

        self.assertEqual(
            cursor.execute.call_count,
            3
        )

    def test_invalid_submission_rejected(self):

        cursor = make_cursor(
            submission_row()
        )

        with self.assertRaises(
            SubmissionValidationFailed
        ):
            submit_draft(
                cursor,
                FARMER,
                101,
                invalid_validator
            )

        # Only the lock query runs.
        # No status update or audit insert.
        self.assertEqual(
            cursor.execute.call_count,
            1
        )

    def test_other_user_cannot_submit(self):

        cursor = make_cursor(
            submission_row()
        )

        with self.assertRaises(
            PermissionDenied
        ):
            submit_draft(
                cursor,
                OTHER_FARMER,
                101,
                valid_validator
            )

    def test_officer_can_approve(self):

        cursor = make_cursor(
            submission_row(
                status="submitted"
            )
        )

        result = review_submission(
            cursor,
            OFFICER,
            101,
            "approved",
            valid_validator
        )

        self.assertEqual(
            result["status"],
            "approved"
        )

        self.assertFalse(
            result["published_to_tree_registry"]
        )

    def test_admin_can_reject(self):

        cursor = make_cursor(
            submission_row(
                status="submitted"
            )
        )

        result = review_submission(
            cursor,
            ADMIN,
            101,
            "rejected",
            valid_validator,
            reason="Incorrect measurement"
        )

        self.assertEqual(
            result["status"],
            "rejected"
        )

    def test_farmer_cannot_approve(self):

        cursor = make_cursor()

        with self.assertRaises(
            PermissionDenied
        ):
            review_submission(
                cursor,
                FARMER,
                101,
                "approved",
                valid_validator
            )

    def test_self_approval_rejected(self):

        cursor = make_cursor(
            submission_row(
                status="submitted",
                created_by="officer_001"
            )
        )

        with self.assertRaises(
            PermissionDenied
        ):
            review_submission(
                cursor,
                OFFICER,
                101,
                "approved",
                valid_validator
            )

    def test_rejection_requires_reason(self):

        cursor = make_cursor(
            submission_row(
                status="submitted"
            )
        )

        with self.assertRaises(
            SubmissionValidationFailed
        ):
            review_submission(
                cursor,
                OFFICER,
                101,
                "rejected",
                valid_validator,
                reason=""
            )

    def test_cannot_review_draft(self):

        cursor = make_cursor(
            submission_row(
                status="draft"
            )
        )

        with self.assertRaises(
            InvalidTransition
        ):
            review_submission(
                cursor,
                OFFICER,
                101,
                "approved",
                valid_validator
            )

    def test_missing_submission(self):

        cursor = make_cursor(None)

        with self.assertRaises(
            SubmissionNotFound
        ):
            lock_submission(
                cursor,
                9999
            )

    def test_approval_revalidates(self):

        cursor = make_cursor(
            submission_row(
                status="submitted"
            )
        )

        with self.assertRaises(
            SubmissionValidationFailed
        ):
            review_submission(
                cursor,
                OFFICER,
                101,
                "approved",
                invalid_validator
            )

        self.assertEqual(
            cursor.execute.call_count,
            1
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)