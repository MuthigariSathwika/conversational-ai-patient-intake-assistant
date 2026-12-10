import unittest

from intake_assistant.summary import render_summary


class SummaryTests(unittest.TestCase):
    def test_renders_available_fields_in_order_and_marks_missing_duration(self) -> None:
        values = {
            "visit_type": "Follow-up",
            "reason": "fictional wellness check",
            "visit_mode": "Telehealth",
        }

        summary = render_summary(values)
        self.assertEqual(
            summary,
            "Intake summary for review:\n"
            "  Visit type: Follow-up\n"
            "  Reason for visit: fictional wellness check\n"
            "  Preferred visit mode: Telehealth\n"
            "  Duration: Not provided",
        )

        summary_with_duration = render_summary({**values, "duration": "2 weeks"})
        self.assertIn("Duration: 2 weeks", summary_with_duration)


if __name__ == "__main__":
    unittest.main()
