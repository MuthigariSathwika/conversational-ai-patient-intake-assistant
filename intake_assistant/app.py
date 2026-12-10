"""Command-line entry point for the synthetic patient intake assistant."""

from .dialogue import IntakeAssistant

def main() -> None:
    assistant = IntakeAssistant()
    print(f"Assistant: {assistant.start()}")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nAssistant: Goodbye.")
            return

        response = assistant.process(message)
        print(f"Assistant: {response}")
        if message.strip().lower() in {"quit", "exit"}:
            return

if __name__ == "__main__":
    main()