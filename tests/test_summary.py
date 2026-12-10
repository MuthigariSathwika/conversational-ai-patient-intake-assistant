"""Tests for formatting the intake review summary.

Run this test file from the project root with:
    python -m unittest discover -s tests -p test_summary.py -v
"""

import unittest

from intake_assistant.summary import render_summary


class SummaryTests(unittest.TestCase):
    def test_renders_available_fields_in_order_and_marks_missing_duration(self) -> None:
        # Required answers are present; duration is intentionally omitted.
        values = {
            "visit_type": "Follow-up",
            "reason": "fictional wellness check",
            "visit_mode": "Telehealth",
        }

        summary = render_summary(values)
        print(f"\nGenerated summary:\n{summary}")
        # Check the exact text, including field order and the missing duration.
        self.assertEqual(
            summary,
            "Intake summary for review:\n"
            "  Visit type: Follow-up\n"
            "  Reason for visit: fictional wellness check\n"
            "  Preferred visit mode: Telehealth\n"
            "  Duration: Not provided",
        )

        # Also check that a provided duration appears in the summary.
        summary_with_duration = render_summary({**values, "duration": "2 weeks"})
        print(f"\nSummary with duration:\n{summary_with_duration}")
        self.assertIn("Duration: 2 weeks", summary_with_duration)


if __name__ == "__main__":
    unittest.main()
