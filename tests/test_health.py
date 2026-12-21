import os
import unittest
from unittest.mock import patch

import psycopg
from fastapi import HTTPException

from app.main import db_check, root


class HealthTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_config(self):
        self.assertIn("message", root())
        with self.assertRaises(HTTPException) as error:
            db_check()
        self.assertEqual(error.exception.status_code, 503)

    @patch.dict(os.environ, {"DATABASE_URL": "postgresql://localhost/demo"})
    @patch("app.main.psycopg.connect", side_effect=psycopg.OperationalError("private"))
    def test_failure_does_not_disclose_driver_message(self, connect):
        with self.assertRaises(HTTPException) as error:
            db_check()
        self.assertEqual(error.exception.status_code, 503)
        self.assertNotIn("private", error.exception.detail)
        connect.assert_called_once_with(os.environ["DATABASE_URL"], connect_timeout=3)
