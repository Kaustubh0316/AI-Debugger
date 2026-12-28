import os
import tempfile
import unittest
from unittest.mock import patch

from ai.ai_service import AIServiceError
from backend.code_executor import CodeExecutionError
from backend.database import DatabaseError, initialize_database
from backend.main import app


class TestBackendAPI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_api.db")
        app.config["TESTING"] = True
        app.config["DATABASE_PATH"] = self.db_path
        initialize_database(db_path=self.db_path)
        self.client = app.test_client()

    def tearDown(self):
        app.config.pop("DATABASE_PATH", None)
        self.temp_dir.cleanup()

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["message"], "Backend is running")

    def test_analyze_success_saves_session(self):
        with patch("backend.main.analyze_code", return_value="1. ERROR TYPE\nNo error") as mock_analyze:
            response = self.client.post(
                "/api/analyze",
                json={
                    "code": "print('Hello World')",
                    "problem_description": "Explain this Python program.",
                    "enabled_skills": ["explanation"],
                    "learning_level": "beginner",
                },
            )

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["analysis"], "1. ERROR TYPE\nNo error")
        self.assertIn("session_id", data)
        mock_analyze.assert_called_once_with(
            code="print('Hello World')",
            problem_description="Explain this Python program.",
            enabled_skills=["explanation"],
            learning_level="beginner",
        )

        # Verify session was persisted in SQLite
        sessions_resp = self.client.get("/api/sessions")
        self.assertEqual(sessions_resp.status_code, 200)
        sessions_data = sessions_resp.get_json()
        self.assertEqual(len(sessions_data["sessions"]), 1)
        self.assertEqual(sessions_data["sessions"][0]["id"], data["session_id"])

    def test_analyze_missing_or_empty_code(self):
        for payload in [{}, {"code": ""}, {"code": "   "}, {"code": 123}]:
            response = self.client.post("/api/analyze", json=payload)
            self.assertEqual(response.status_code, 400)
            data = response.get_json()
            self.assertFalse(data["success"])
            self.assertEqual(data["error"]["code"], "INVALID_INPUT")

    def test_analyze_invalid_json(self):
        response = self.client.post(
            "/api/analyze",
            data="{bad json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "INVALID_JSON")

    def test_analyze_invalid_skills(self):
        for skills in [["unknown_skill"], []]:
            response = self.client.post(
                "/api/analyze",
                json={
                    "code": "print(1)",
                    "problem_description": "Test",
                    "enabled_skills": skills,
                    "learning_level": "beginner",
                },
            )
            self.assertEqual(response.status_code, 400)
            data = response.get_json()
            self.assertFalse(data["success"])
            self.assertEqual(data["error"]["code"], "INVALID_SKILLS")

    def test_analyze_unsupported_learning_level(self):
        response = self.client.post(
            "/api/analyze",
            json={
                "code": "print(1)",
                "problem_description": "Test",
                "enabled_skills": ["syntax"],
                "learning_level": "expert_guru",
            },
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "UNSUPPORTED_LEARNING_LEVEL")

    def test_analyze_ai_service_failure_does_not_save_session(self):
        with patch(
            "backend.main.analyze_code",
            side_effect=AIServiceError(
                "Gemini API request failed (UNAVAILABLE): Service down",
                category="api_error",
            ),
        ):
            response = self.client.post(
                "/api/analyze",
                json={
                    "code": "print(1)",
                    "problem_description": "Test",
                    "enabled_skills": ["syntax"],
                    "learning_level": "beginner",
                },
            )

        self.assertEqual(response.status_code, 502)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "AI_SERVICE_ERROR")
        self.assertIn("Gemini API request failed", data["error"]["message"])

        # Failed analysis must not create a saved session
        sessions_resp = self.client.get("/api/sessions")
        self.assertEqual(sessions_resp.get_json()["sessions"], [])

    def test_get_and_delete_session_endpoints(self):
        with patch("backend.main.analyze_code", return_value="Saved analysis"):
            create_resp = self.client.post(
                "/api/analyze",
                json={
                    "code": "x = 1",
                    "problem_description": "Check x",
                    "enabled_skills": ["syntax"],
                    "learning_level": "beginner",
                },
            )
        session_id = create_resp.get_json()["session_id"]

        get_resp = self.client.get(f"/api/sessions/{session_id}")
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.get_json()["session"]["code"], "x = 1")

        delete_resp = self.client.delete(f"/api/sessions/{session_id}")
        self.assertEqual(delete_resp.status_code, 200)
        self.assertEqual(delete_resp.get_json()["deleted_id"], session_id)

        missing_get = self.client.get(f"/api/sessions/{session_id}")
        self.assertEqual(missing_get.status_code, 404)
        self.assertEqual(missing_get.get_json()["error"]["code"], "SESSION_NOT_FOUND")

        missing_delete = self.client.delete(f"/api/sessions/{session_id}")
        self.assertEqual(missing_delete.status_code, 404)

    def test_execute_success_and_validation(self):
        with patch(
            "backend.main.execute_python_code",
            return_value={
                "status": "completed",
                "stdout": "Hello DebugLab!\n",
                "stderr": "",
                "exit_code": 0,
            },
        ):
            response = self.client.post(
                "/api/execute",
                json={"code": "print('Hello DebugLab!')"},
            )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["execution"]["status"], "completed")
        self.assertEqual(data["execution"]["stdout"], "Hello DebugLab!\n")

        bad_json = self.client.post(
            "/api/execute", data="{bad", content_type="application/json"
        )
        self.assertEqual(bad_json.status_code, 400)
        self.assertEqual(bad_json.get_json()["error"]["code"], "INVALID_JSON")

        empty_code = self.client.post("/api/execute", json={"code": "   "})
        self.assertEqual(empty_code.status_code, 400)
        self.assertEqual(empty_code.get_json()["error"]["code"], "INVALID_INPUT")

    def test_execute_docker_unavailable(self):
        with patch(
            "backend.main.execute_python_code",
            side_effect=CodeExecutionError(
                "Docker is not available.", category="docker_unavailable"
            ),
        ):
            response = self.client.post("/api/execute", json={"code": "print(1)"})

        self.assertEqual(response.status_code, 503)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "DOCKER_UNAVAILABLE")

    def test_analyze_oversized_input_rejected(self):
        response = self.client.post(
            "/api/analyze",
            json={
                "code": "x = 1\n" * 2000,
                "problem_description": "Test",
                "enabled_skills": ["syntax"],
                "learning_level": "beginner",
            },
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "INVALID_INPUT")

    def test_sessions_database_error_returns_500_without_sql_details(self):
        with patch(
            "backend.main.get_all_sessions",
            side_effect=DatabaseError("Failed to retrieve debugging sessions."),
        ):
            response = self.client.get("/api/sessions")

        self.assertEqual(response.status_code, 500)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "DATABASE_ERROR")

    def test_oversized_http_payload_returns_413(self):
        huge_body = '{"code": "' + ("a" * (70 * 1024)) + '"}'
        response = self.client.post(
            "/api/analyze",
            data=huge_body,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 413)
        data = response.get_json()
        self.assertFalse(data["success"])
        self.assertEqual(data["error"]["code"], "PAYLOAD_TOO_LARGE")


if __name__ == "__main__":
    unittest.main()
