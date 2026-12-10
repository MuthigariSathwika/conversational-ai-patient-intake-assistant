"""Tests for schema.py

Run this test file from the project root with:
    python -m unittest discover -s tests -p test_schema.py -v
"""
import unittest

from intake_assistant.schema import normalize_field_label, validate_value


class SchemaTests(unittest.TestCase):
    def test_normalizes_field_labels_and_aliases(self) -> None:
        self.assertEqual(normalize_field_label(" Preferred_visit-mode "), "visit_mode")
        self.assertEqual(normalize_field_label("reason for visit"), "reason")
        self.assertIsNone(normalize_field_label("patient id"))

    def test_normalizes_choice_aliases(self) -> None:
        self.assertEqual(validate_value("visit_type", "follow up"), ("Follow-up", None))
        self.assertEqual(validate_value("visit_mode", "virtual"), ("Telehealth", None))

    def test_trims_free_text_and_enforces_length(self) -> None:
        self.assertEqual(validate_value("reason", "  routine demo  "), ("routine demo", None))

        value, error = validate_value("reason", "x" * 241)
        self.assertIsNone(value)
        self.assertIn("240 characters or fewer", error)

    def test_rejects_empty_invalid_control_and_unknown_values(self) -> None:
        self.assertIsNotNone(validate_value("reason", " ")[1])
        self.assertIsNotNone(validate_value("visit_type", "emergency")[1])
        self.assertIn("control characters", validate_value("reason", "bad\x01value")[1])
        self.assertIsNotNone(validate_value("patient_id", "synthetic-001")[1])


if __name__ == "__main__":
    unittest.main()
