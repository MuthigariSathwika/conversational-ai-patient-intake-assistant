"""
File: app.py

Purpose:
This file is the command-line entry point of the Patient Intake Assistant.
It allows the user to interact with the assistant through the terminal.

Command to run this file from the project root:
python -m intake_assistant.app

Expected result:
The application starts, displays a welcome message, and allows
the user to interact with the Patient Intake Assistant.
"""

# Import the IntakeAssistant class from the dialogue module
from .dialogue import IntakeAssistant

# Define the main function to run the application
def main() -> None:

    # Create an object of the IntakeAssistant class
    assistant = IntakeAssistant()

    # Display the welcome message from the assistant
    print(f"Assistant: {assistant.start()}")

    # Keep the conversation running until the user exits
    while True:
        try:
            # Accept a message from the user through the terminal
            message = input("You: ")

        # Handle cases where input ends or the user presses Ctrl+C
        except (EOFError, KeyboardInterrupt):

            # Display a goodbye message and stop the application
            print("\nAssistant: Goodbye.")
            return

        # Send the user's message to the assistant for processing
        response = assistant.process(message)

        # Display the assistant's response
        print(f"Assistant: {response}")

        # Check whether the user entered quit or exit
        if message.strip().lower() in {"quit", "exit"}:

            # Stop the application
            return


# Run the application when this file is executed directly
if __name__ == "__main__":
    main()