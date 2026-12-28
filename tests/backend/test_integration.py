"""
Integration scenario tests for DebugLab.

Covers all five required end-to-end scenarios (syntax error, runtime error,
logical error, successful program, and session persistence) through the Flask
API, SQLite database, and prompt construction. AI calls are mocked in this
automated suite to avoid consuming API quota; live Gemini + Docker checks are
executed separately.
"""

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ai.prompts import build_analysis_prompt
from backend.database import initialize_database
from backend.main import app

EXAMPLES_DIR = Path(__file__).resolve().parent.parent.parent / "examples"


class TestIntegrationScenarios(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_integration.db")
        app.config["TESTING"] = True
        app.config["DATABASE_PATH"] = self.db_path
        initialize_database(db_path=self.db_path)
        self.client = app.test_client()

    def tearDown(self):
        app.config.pop("DATABASE_PATH", None)
        self.temp_dir.cleanup()

    def test_scenario_1_syntax_error_separate_execute_and_analyze(self):
        code = (EXAMPLES_DIR / "syntax_error_sample.py").read_text(encoding="utf-8")

        with patch(
            "backend.main.execute_python_code",
            return_value={
                "status": "error",
                "stdout": "",
                "stderr": "SyntaxError: '(' was never closed",
                "exit_code": 1,
            },
        ):
            exec_resp = self.client.post("/api/execute", json={"code": code})

        self.assertEqual(exec_resp.status_code, 200)
        self.assertEqual(exec_resp.get_json()["execution"]["status"], "error")
        self.assertIn("SyntaxError", exec_resp.get_json()["execution"]["stderr"])

        with patch(
            "backend.main.analyze_code",
            return_value="1. ERROR TYPE\nSyntaxError\n2. WHAT HAPPENED?\nMissing closing parenthesis.",
        ):
            analyze_resp = self.client.post(
                "/api/analyze",
                json={
                    "code": code,
                    "problem_description": "Syntax error when running greet()",
                    "enabled_skills": ["syntax"],
                    "learning_level": "beginner",
                },
            )

        self.assertEqual(analyze_resp.status_code, 200)
        self.assertTrue(analyze_resp.get_json()["success"])
        self.assertIn("SyntaxError", analyze_resp.get_json()["analysis"])

    def test_scenario_2_runtime_error_flow(self):
        code = (EXAMPLES_DIR / "runtime_error_sample.py").read_text(encoding="utf-8")

        with patch(
            "backend.main.execute_python_code",
            return_value={
                "status": "error",
                "stdout": "",
                "stderr": "ZeroDivisionError: division by zero",
                "exit_code": 1,
            },
        ):
            exec_resp = self.client.post("/api/execute", json={"code": code})

        self.assertEqual(exec_resp.status_code, 200)
        self.assertIn("ZeroDivisionError", exec_resp.get_json()["execution"]["stderr"])

        with patch(
            "backend.main.analyze_code",
            return_value="1. ERROR TYPE\nRuntime error (ZeroDivisionError)",
        ):
            analyze_resp = self.client.post(
                "/api/analyze",
                json={
                    "code": code,
                    "problem_description": "Crashes on empty list",
                    "enabled_skills": ["runtime"],
                    "learning_level": "beginner",
                },
            )

        self.assertEqual(analyze_resp.status_code, 200)
        self.assertIn("ZeroDivisionError", analyze_resp.get_json()["analysis"])

    def test_scenario_3_logical_error_and_clarifying_prompt(self):
        code = (EXAMPLES_DIR / "logical_error_sample.py").read_text(encoding="utf-8")
        prompt = build_analysis_prompt(code, "", ["logical"], "beginner")
        self.assertIn("ask a clarifying question", prompt)

        with patch(
            "backend.main.execute_python_code",
            return_value={
                "status": "completed",
                "stdout": "Average of 10 and 20: 20.0\n",
                "stderr": "",
                "exit_code": 0,
            },
        ):
            exec_resp = self.client.post("/api/execute", json={"code": code})

        self.assertEqual(exec_resp.status_code, 200)
        self.assertEqual(exec_resp.get_json()["execution"]["status"], "completed")
        self.assertIn("20.0", exec_resp.get_json()["execution"]["stdout"])

        with patch(
            "backend.main.analyze_code",
            return_value="1. ERROR TYPE\nLogical error\nOperator precedence divides b by 2 first.",
        ):
            analyze_resp = self.client.post(
                "/api/analyze",
                json={
                    "code": code,
                    "problem_description": "Expected 15.0 but got 20.0",
                    "enabled_skills": ["logical"],
                    "learning_level": "beginner",
                },
            )

        self.assertEqual(analyze_resp.status_code, 200)
        self.assertIn("Logical error", analyze_resp.get_json()["analysis"])

    def test_scenario_4_successful_program(self):
        code = (EXAMPLES_DIR / "working_program_sample.py").read_text(encoding="utf-8")

        with patch(
            "backend.main.execute_python_code",
            return_value={
                "status": "completed",
                "stdout": "5! = 120\n",
                "stderr": "",
                "exit_code": 0,
            },
        ):
            exec_resp = self.client.post("/api/execute", json={"code": code})

        self.assertEqual(exec_resp.status_code, 200)
        self.assertEqual(exec_resp.get_json()["execution"]["stdout"], "5! = 120\n")

        with patch(
            "backend.main.analyze_code",
            return_value="1. ERROR TYPE\nNo error present.",
        ):
            analyze_resp = self.client.post(
                "/api/analyze",
                json={
                    "code": code,
                    "problem_description": "Explain how factorial works.",
                    "enabled_skills": ["explanation"],
                    "learning_level": "beginner",
                },
            )

        self.assertEqual(analyze_resp.status_code, 200)
        self.assertIn("No error", analyze_resp.get_json()["analysis"])

    def test_scenario_5_session_persistence_roundtrip(self):
        code = (EXAMPLES_DIR / "working_program_sample.py").read_text(encoding="utf-8")

        with patch("backend.main.analyze_code", return_value="Saved factorial explanation"):
            create_resp = self.client.post(
                "/api/analyze",
                json={
                    "code": code,
                    "problem_description": "Explain factorial",
                    "enabled_skills": ["explanation", "syntax"],
                    "learning_level": "intermediate",
                },
            )

        session_id = create_resp.get_json()["session_id"]
        list_resp = self.client.get("/api/sessions")
        sessions = list_resp.get_json()["sessions"]
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["id"], session_id)

        restore_resp = self.client.get(f"/api/sessions/{session_id}")
        restored = restore_resp.get_json()["session"]
        self.assertEqual(restored["code"], code)
        self.assertEqual(restored["enabled_skills"], ["explanation", "syntax"])
        self.assertEqual(restored["learning_level"], "intermediate")
        self.assertEqual(restored["analysis"], "Saved factorial explanation")


if __name__ == "__main__":
    unittest.main()
