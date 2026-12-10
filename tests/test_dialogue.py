"""
Tests for the dialogue module.
Verifies conversation flow, state management, input validation, and command handling.

Run this test file from the project root with:
    python3 -m unittest tests.test_dialogue -v
"""
import unittest

from intake_assistant import IntakeAssistant


def complete_intake(assistant: IntakeAssistant) -> str:
    """Helper function: Complete a full intake by providing all three required fields."""
    assistant.process("follow-up")
    assistant.process("fictional wellness check")
    return assistant.process("telehealth")


class DialogueTests(unittest.TestCase):
    """Test suite for IntakeAssistant conversation logic and state management."""

    def setUp(self) -> None:
        """Create a fresh assistant instance before each test to avoid state leakage between tests."""
        self.assistant = IntakeAssistant()

    def test_collects_required_fields_across_turns(self) -> None:
        """
        CHALLENGE: State Machine - Sequential Field Collection
        
        Test that the assistant:
        1. Asks for visit type first
        2. After receiving visit type, asks for reason
        3. After receiving reason, asks for visit mode
        4. After receiving all three, shows complete summary
        
        This demonstrates the conversation state machine working correctly across multiple turns.
        """
        # First response should ask for reason (visit type is next required field)
        first = self.assistant.process("follow-up")
        self.assertIn("reason for the visit", first)
        
        # Second response should ask for visit mode (reason is now filled)
        second = self.assistant.process("fictional wellness check")
        self.assertIn("preferred visit mode", second)
        
        # Third response should trigger review summary (all required fields filled)
        final = self.assistant.process("telehealth")
        self.assertIn("Visit type: Follow-up", final)
        self.assertIn("Reason for visit: fictional wellness check", final)
        self.assertIn("Preferred visit mode: Telehealth", final)

    def test_accepts_labeled_fields_out_of_order_and_applies_correction(self) -> None:
        """
        CHALLENGE: Flexible Parsing & Lazy Assignment
        
        Test that the assistant:
        1. Accepts labeled fields (visit mode: in-person) instead of plain answers
        2. Accepts fields OUT OF ORDER (visit mode before visit type)
        3. Accepts corrections using 'change X to Y' format
        4. Keeps non-corrected fields intact when making corrections
        
        This demonstrates flexible input parsing and intelligent field assignment.
        """
        # Provide fields out of order using labels
        self.assistant.process("visit mode: in-person")
        self.assistant.process("reason: fictional annual visit")
        
        # At this point, only visit type is missing, so the summary won't appear yet
        response = self.assistant.process("visit type: routine check-up")
        self.assertIn("Visit type: Routine check-up", response)

        # Now make a correction using the 'change X to Y' format
        corrected = self.assistant.process("change visit mode to telehealth")
        
        # Verify the corrected field appears in the updated summary
        self.assertIn("Preferred visit mode: Telehealth", corrected)
        
        # Verify other fields remained unchanged
        self.assertIn("Reason for visit: fictional annual visit", corrected)

    def test_missing_fields_and_invalid_inputs_are_handled(self) -> None:
        """
        CHALLENGE: Safe Validation & Guard Checks
        
        Test that the assistant:
        1. Prevents review when required fields are missing (guard check)
        2. Rejects invalid choice values and keeps old value intact
        3. Rejects empty input without storing anything
        4. Rejects input exceeding length limits
        5. Rejects unknown field names
        
        This demonstrates defensive input handling that never overwrites good data with bad input.
        """
        # Test 1: Can't review without all required fields
        response = self.assistant.process("review")
        self.assertIn("Cannot show a complete summary", response)
        self.assertNotIn("Intake summary for review", response)

        # Test 2: Fill visit type with valid value
        self.assistant.process("visit type: follow-up")
        
        # Test 2b: Try invalid visit type, verify old value is kept
        response = self.assistant.process("visit type: emergency")  # Not a valid choice
        self.assertIn("Choose one of", response)
        # Old value "Follow-up" should still be there
        self.assertEqual(self.assistant.values["visit_type"], "Follow-up")

        # Test 3: Empty input (just spaces) is rejected and nothing stored
        response = self.assistant.process("   ")
        self.assertIn("Please enter a value", response)
        self.assertNotIn("reason", self.assistant.values)  # Reason not stored

        # Test 4: Input exceeding max length is rejected and nothing stored
        response = self.assistant.process("reason: " + ("x" * 241))  # 241 chars (max is 240)
        self.assertIn("240 characters or fewer", response)
        self.assertNotIn("reason", self.assistant.values)  # Reason not stored

        # Test 5: Unknown field name is rejected
        response = self.assistant.process("patient id: synthetic-001")
        self.assertIn("not a recognized field", response)

    def test_optional_duration_is_included(self) -> None:
        """
        CHALLENGE: Optional Fields
        
        Test that optional fields (duration) are:
        1. Accepted and stored when provided
        2. Included in the summary
        3. Don't block completion (all required fields present without it)
        
        This demonstrates that optional fields work alongside required fields.
        """
        # Provide optional duration before required fields
        self.assistant.process("duration: 2 weeks")
        
        # Complete intake with required fields
        response = complete_intake(self.assistant)
        
        # Verify duration is included in the summary
        self.assertIn("Duration: 2 weeks", response)

    def test_confirmation_restart_and_help_commands(self) -> None:
        """
        CHALLENGE: State Transitions & Command Handling
        
        Test that the assistant:
        1. Accepts 'confirm' command during review to mark as reviewed
        2. Shows appropriate message that nothing was saved
        3. Sets reviewed flag to True (end state)
        4. Accepts 'restart' command to clear all data and state
        5. Accepts 'help' command and shows field names and formats
        
        This demonstrates command handling and state machine transitions.
        """
        # Complete a full intake to get to review state
        complete_intake(self.assistant)
        
        # Test 1: Confirm the summary
        response = self.assistant.process("confirm")
        self.assertIn("marked reviewed", response)
        self.assertIn("Nothing was saved or sent", response)
        self.assertTrue(self.assistant.reviewed)  # reviewed flag should be True

        # Test 2: Restart command clears everything
        response = self.assistant.process("restart")
        self.assertIn("Intake restarted", response)
        self.assertEqual(self.assistant.values, {})  # All data cleared
        self.assertFalse(self.assistant.reviewed)  # reviewed flag reset

        # Test 3: Help command shows guidance
        response = self.assistant.process("help")
        self.assertIn("field: value", response)  # Shows input format
        self.assertIn("Use invented text only", response)  # Shows safety reminder


if __name__ == "__main__":
    # Run all tests with verbose output
    unittest.main()
