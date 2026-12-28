import os
import unittest
from unittest.mock import MagicMock, patch

from ai.ai_service import AIServiceError, analyze_code
from ai.skills import (
    format_skills_for_prompt,
    get_all_skills,
    get_default_skill_ids,
    get_enabled_skills,
    get_skill,
    validate_skills,
)


class TestAISkills(unittest.TestCase):
    def test_all_four_skills_available(self):
        skills = get_all_skills()
        skill_ids = {skill["id"] for skill in skills}
        self.assertEqual(skill_ids, {"syntax", "runtime", "logical", "explanation"})
        self.assertEqual(
            set(get_default_skill_ids()),
            {"syntax", "runtime", "logical", "explanation"},
        )

    def test_skill_names_and_descriptions_returned_correctly(self):
        expected_names = {
            "syntax": "Syntax Debugging",
            "runtime": "Runtime Debugging",
            "logical": "Logical Debugging",
            "explanation": "Code Explanation",
        }
        for skill_id, expected_name in expected_names.items():
            skill = get_skill(skill_id)
            self.assertIsNotNone(skill)
            self.assertEqual(skill["id"], skill_id)
            self.assertEqual(skill["name"], expected_name)
            self.assertTrue(len(skill["description"]) > 10)

        self.assertIsNone(get_skill("nonexistent"))

    def test_valid_skill_selections_accepted_and_normalized(self):
        selected = validate_skills(["syntax", " Runtime ", "syntax", "explanation"])
        self.assertEqual(selected, ["syntax", "runtime", "explanation"])

        enabled = get_enabled_skills(["logical", "syntax"])
        self.assertEqual([item["id"] for item in enabled], ["logical", "syntax"])

        formatted = format_skills_for_prompt(["syntax"])
        self.assertEqual(len(formatted), 1)
        self.assertIn("Syntax Debugging", formatted[0])

    def test_invalid_skill_selections_handled(self):
        with self.assertRaises(ValueError) as ctx:
            validate_skills(["syntax", "magic_fix"])
        self.assertIn("Unsupported skill(s)", str(ctx.exception))

        with self.assertRaises(ValueError):
            validate_skills("syntax")

        with self.assertRaises(ValueError):
            validate_skills([123])

    def test_empty_selections_handled(self):
        with self.assertRaises(ValueError) as ctx:
            validate_skills([])
        self.assertIn("At least one debugging skill", str(ctx.exception))

        with self.assertRaises(ValueError):
            validate_skills(None)

        self.assertEqual(validate_skills([], allow_empty=True), [])
        self.assertEqual(validate_skills(None, allow_empty=True), [])

    def test_ai_service_uses_skill_validation_and_formatting(self):
        with self.assertRaises(AIServiceError) as ctx:
            analyze_code("print(1)", "test", ["invalid_skill"])
        self.assertEqual(ctx.exception.category, "validation")

        mock_client = MagicMock()
        mock_client.models.generate_content.return_value = MagicMock(
            text="1. ERROR TYPE\nSyntaxError"
        )
        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "dummy-key", "GEMINI_MODEL": "gemini-test"},
            clear=False,
        ):
            with patch("ai.ai_service.load_dotenv"):
                with patch("ai.ai_service.genai.Client", return_value=mock_client):
                    analyze_code("print(1", "Missing paren", ["syntax", "runtime"])
                    prompt_sent = mock_client.models.generate_content.call_args.kwargs[
                        "contents"
                    ]
                    self.assertIn("Syntax Debugging", prompt_sent)
                    self.assertIn("Runtime Debugging", prompt_sent)


if __name__ == "__main__":
    unittest.main()
