"""
File: test_app.py

Purpose:
This file tests the basic working of the Patient Intake Assistant
application.

Command to run this file from the project root:
python -m unittest tests.test_app -v

Expected result:
Both test methods should pass successfully.
"""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

# Import the main function of our application
from intake_assistant.app import main

# Create a class to test the application
class AppTests(unittest.TestCase):

    # Test whether the application starts and exits when the user types quit
    def test_main_prints_greeting_and_exits_on_quit(self) -> None:

        # Create a temporary place to store printed messages
        output = StringIO()

        # Simulate the user typing "quit" and capture application output
        with patch("builtins.input", side_effect=["quit"]), redirect_stdout(output):
            main()

        # Check whether the welcome message is displayed
        self.assertIn(
            "Assistant: Welcome to the synthetic patient intake demo.",
            output.getvalue()
        )

        # Check whether the goodbye message is displayed
        self.assertIn("Assistant: Goodbye.", output.getvalue())

    # Test whether the application exits safely when interrupted
    def test_main_exits_cleanly_on_eof_or_keyboard_interrupt(self) -> None:

        # Test two types of interruptions
        for interruption in (EOFError, KeyboardInterrupt):

            # Run each interruption as a separate subtest
            with self.subTest(interruption=interruption):

                # Store the application output
                output = StringIO()

                # Simulate the interruption and capture printed messages
                with patch("builtins.input", side_effect=interruption), redirect_stdout(output):
                    main()

                # Check whether the application displays the goodbye message
                self.assertIn("Assistant: Goodbye.", output.getvalue())


# Run all test cases when this file is executed directly
if __name__ == "__main__":
    unittest.main()
