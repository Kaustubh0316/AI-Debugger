import os
import tempfile
import unittest

from backend.database import create_session, initialize_database
from backend.main import app
from backend.report_generator import generate_debugging_report


SAMPLE_ANALYSIS = """1. ERROR TYPE
Runtime error (ZeroDivisionError)

2. WHAT HAPPENED?
Division by zero occurred when calculating the average of an empty list.

3. WHY DID IT HAPPEN?
len(numbers) evaluated to 0.

6. SUGGESTED CORRECTION
```python
if not numbers:
    return 0
```

7. EXPLANATION OF THE CORRECTION
Guarding against an empty list prevents dividing by zero.

8. PREVENTION TIPS
Always check for empty collections before dividing by their length.
"""


class TestReportGenerator(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_report.db")
        app.config["TESTING"] = True
        app.config["DATABASE_PATH"] = self.db_path
        initialize_database(db_path=self.db_path)
        self.client = app.test_client()

    def tearDown(self):
        app.config.pop("DATABASE_PATH", None)
        self.temp_dir.cleanup()

    def test_generate_report_without_execution_marks_not_performed(self):
        session = create_session(
            code="print(10 / 0)",
            problem_description="Crashes with ZeroDivisionError",
            enabled_skills=["runtime"],
            learning_level="beginner",
            analysis=SAMPLE_ANALYSIS,
            db_path=self.db_path,
        )
        report = generate_debugging_report(session)
        self.assertIn("# DebugLab — Automated Debugging Report", report)
        self.assertIn(f"`{session['id']}`", report)
        self.assertIn("AI suggestion generated — Execution not performed", report)
        self.assertIn("len(numbers) evaluated to 0.", report)
        self.assertIn("Always check for empty collections", report)

    def test_generate_report_endpoint_with_execution_result(self):
        session = create_session(
            code="print(10 / 0)",
            problem_description="Division by zero",
            enabled_skills=["runtime"],
            learning_level="beginner",
            analysis=SAMPLE_ANALYSIS,
            db_path=self.db_path,
        )

        resp = self.client.post(
            f"/api/sessions/{session['id']}/report",
            json={
                "execution": {
                    "status": "error",
                    "stdout": "",
                    "stderr": "ZeroDivisionError: division by zero",
                    "exit_code": 1,
                }
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["filename"], f"debuglab_report_session_{session['id']}.md")
        self.assertIn("Execution failed (exit code 1)", data["report"])
        self.assertIn("ZeroDivisionError: division by zero", data["report"])

    def test_report_for_missing_session_returns_404(self):
        resp = self.client.get("/api/sessions/9999/report")
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.get_json()["error"]["code"], "SESSION_NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
