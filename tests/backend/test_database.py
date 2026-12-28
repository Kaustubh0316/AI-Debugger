import os
import tempfile
import unittest

from backend.database import (
    create_session,
    delete_session,
    get_all_sessions,
    get_session_by_id,
    initialize_database,
)


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_debuglab.db")
        initialize_database(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initialize_database_creates_file_and_empty_sessions(self):
        self.assertTrue(os.path.exists(self.db_path))
        self.assertEqual(get_all_sessions(db_path=self.db_path), [])

    def test_create_and_get_session_by_id(self):
        created = create_session(
            code="print('hi')",
            problem_description="Explain print",
            enabled_skills=["explanation"],
            learning_level="beginner",
            analysis="1. ERROR TYPE\nNo error",
            db_path=self.db_path,
        )

        self.assertIsNotNone(created["id"])
        self.assertEqual(created["title"], "Explain print")
        self.assertEqual(created["code"], "print('hi')")
        self.assertEqual(created["enabled_skills"], ["explanation"])
        self.assertEqual(created["learning_level"], "beginner")
        self.assertIn("T", created["created_at"])

        fetched = get_session_by_id(created["id"], db_path=self.db_path)
        self.assertEqual(fetched, created)

    def test_get_all_sessions_ordered_newest_first(self):
        first = create_session(
            code="x = 1",
            problem_description="First session",
            enabled_skills=["syntax"],
            learning_level="beginner",
            analysis="Analysis 1",
            db_path=self.db_path,
        )
        second = create_session(
            code="y = 2",
            problem_description="Second session",
            enabled_skills=["runtime"],
            learning_level="intermediate",
            analysis="Analysis 2",
            db_path=self.db_path,
        )

        sessions = get_all_sessions(db_path=self.db_path)
        self.assertEqual(len(sessions), 2)
        self.assertEqual(sessions[0]["id"], second["id"])
        self.assertEqual(sessions[1]["id"], first["id"])

    def test_get_nonexistent_session_returns_none(self):
        self.assertIsNone(get_session_by_id(9999, db_path=self.db_path))

    def test_delete_session(self):
        created = create_session(
            code="a = 1",
            problem_description="To delete",
            enabled_skills=["logical"],
            learning_level="beginner",
            analysis="Analysis",
            db_path=self.db_path,
        )

        self.assertTrue(delete_session(created["id"], db_path=self.db_path))
        self.assertIsNone(get_session_by_id(created["id"], db_path=self.db_path))
        self.assertFalse(delete_session(created["id"], db_path=self.db_path))


if __name__ == "__main__":
    unittest.main()
