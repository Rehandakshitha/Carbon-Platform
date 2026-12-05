import os
import unittest

from unittest.mock import patch

from fastapi import HTTPException

from app.workflow_api import (
    resolve_actor,
    get_actor
)

from app.main import app


TOKENS = {
    "CARBON_FARMER_TOKEN": "f" * 40,
    "CARBON_OFFICER_TOKEN": "o" * 40,
    "CARBON_ADMIN_TOKEN": "a" * 40,
    "CARBON_AUDITOR_TOKEN": "u" * 40
}


class TestWorkflowAPI(unittest.TestCase):

    def test_farmer_identity(self):

        with patch.dict(
            os.environ,
            TOKENS,
            clear=True
        ):

            actor = resolve_actor(
                TOKENS["CARBON_FARMER_TOKEN"]
            )

            self.assertEqual(
                actor.role,
                "farmer"
            )

    def test_officer_identity(self):

        with patch.dict(
            os.environ,
            TOKENS,
            clear=True
        ):

            actor = resolve_actor(
                TOKENS["CARBON_OFFICER_TOKEN"]
            )

            self.assertEqual(
                actor.role,
                "field_officer"
            )

    def test_admin_identity(self):

        with patch.dict(
            os.environ,
            TOKENS,
            clear=True
        ):

            actor = resolve_actor(
                TOKENS["CARBON_ADMIN_TOKEN"]
            )

            self.assertEqual(
                actor.role,
                "admin"
            )

    def test_auditor_identity(self):

        with patch.dict(
            os.environ,
            TOKENS,
            clear=True
        ):

            actor = resolve_actor(
                TOKENS["CARBON_AUDITOR_TOKEN"]
            )

            self.assertEqual(
                actor.role,
                "auditor"
            )

    def test_invalid_token(self):

        with patch.dict(
            os.environ,
            TOKENS,
            clear=True
        ):

            with self.assertRaises(
                HTTPException
            ) as context:

                resolve_actor(
                    "invalid-token"
                )

            self.assertEqual(
                context.exception.status_code,
                401
            )

    def test_missing_configuration(self):

        with patch.dict(
            os.environ,
            {},
            clear=True
        ):

            with self.assertRaises(
                HTTPException
            ) as context:

                resolve_actor("anything")

            self.assertEqual(
                context.exception.status_code,
                503
            )

    def test_duplicate_tokens_rejected(self):

        settings = dict(TOKENS)

        settings["CARBON_ADMIN_TOKEN"] = (
            settings["CARBON_FARMER_TOKEN"]
        )

        with patch.dict(
            os.environ,
            settings,
            clear=True
        ):

            with self.assertRaises(
                HTTPException
            ) as context:

                resolve_actor(
                    settings["CARBON_FARMER_TOKEN"]
                )

            self.assertEqual(
                context.exception.status_code,
                503
            )

    def test_short_token_configuration(self):

        settings = dict(TOKENS)

        settings["CARBON_ADMIN_TOKEN"] = "short"

        with patch.dict(
            os.environ,
            settings,
            clear=True
        ):

            with self.assertRaises(
                HTTPException
            ) as context:

                resolve_actor(
                    settings["CARBON_FARMER_TOKEN"]
                )

            self.assertEqual(
                context.exception.status_code,
                503
            )

    def test_missing_credentials_rejected(self):

        with self.assertRaises(
            HTTPException
        ) as context:

            get_actor(None)

        self.assertEqual(
            context.exception.status_code,
            401
        )

    def test_workflow_routes_registered(self):

        paths = {
            route.path
            for route in app.routes
        }

        required = {
            "/api/workflow/drafts",
            "/api/workflow/drafts/{submission_id}",
            "/api/workflow/drafts/{submission_id}/submit",
            "/api/workflow/submissions/{submission_id}/review",
            "/api/workflow/submissions/{submission_id}",
            "/api/workflow/review-queue"
        }

        self.assertTrue(
            required.issubset(paths)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)