import unittest

from intake_assistant import IntakeAssistant


def complete_intake(assistant: IntakeAssistant) -> str:
    assistant.process("follow-up")
    assistant.process("fictional wellness check")
    return assistant.process("telehealth")


class DialogueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assistant = IntakeAssistant()

    def test_collects_required_fields_across_turns(self) -> None:
        first = self.assistant.process("follow-up")
        second = self.assistant.process("fictional wellness check")
        final = self.assistant.process("telehealth")
        self.assertIn("reason for the visit", first)
        self.assertIn("preferred visit mode", second)
        self.assertIn("Visit type: Follow-up", final)
        self.assertIn("Reason for visit: fictional wellness check", final)
        self.assertIn("Preferred visit mode: Telehealth", final)

    def test_accepts_labeled_fields_out_of_order_and_applies_correction(self) -> None:
        self.assistant.process("visit mode: in-person")
        self.assistant.process("reason: fictional annual visit")
        response = self.assistant.process("visit type: routine check-up")
        self.assertIn("Visit type: Routine check-up", response)

        corrected = self.assistant.process("change visit mode to telehealth")
        self.assertIn("Preferred visit mode: Telehealth", corrected)
        self.assertIn("Reason for visit: fictional annual visit", corrected)

    def test_missing_fields_and_invalid_inputs_are_handled(self) -> None:
        response = self.assistant.process("review")
        self.assertIn("Cannot show a complete summary", response)
        self.assertNotIn("Intake summary for review", response)

        self.assistant.process("visit type: follow-up")
        response = self.assistant.process("visit type: emergency")
        self.assertIn("Choose one of", response)
        self.assertEqual(self.assistant.values["visit_type"], "Follow-up")

        response = self.assistant.process("   ")
        self.assertIn("Please enter a value", response)
        self.assertNotIn("reason", self.assistant.values)

        response = self.assistant.process("reason: " + ("x" * 241))
        self.assertIn("240 characters or fewer", response)
        self.assertNotIn("reason", self.assistant.values)

        response = self.assistant.process("patient id: synthetic-001")
        self.assertIn("not a recognized field", response)

    def test_optional_duration_is_included(self) -> None:
        self.assistant.process("duration: 2 weeks")
        response = complete_intake(self.assistant)
        self.assertIn("Duration: 2 weeks", response)

    def test_confirmation_restart_and_help_commands(self) -> None:
        complete_intake(self.assistant)
        response = self.assistant.process("confirm")
        self.assertIn("marked reviewed", response)
        self.assertIn("Nothing was saved or sent", response)
        self.assertTrue(self.assistant.reviewed)

        response = self.assistant.process("restart")
        self.assertIn("Intake restarted", response)
        self.assertEqual(self.assistant.values, {})
        self.assertFalse(self.assistant.reviewed)

        response = self.assistant.process("help")
        self.assertIn("field: value", response)
        self.assertIn("Use invented text only", response)


if __name__ == "__main__":
    unittest.main()
