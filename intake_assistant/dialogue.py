"""Multi-turn intake state, validation, corrections, and review flow."""

import re

from .schema import FIELD_BY_KEY, FIELD_SPECS, REQUIRED_FIELDS, normalize_field_label, validate_value
from .summary import render_summary


# Regex pattern to match correction commands like "change visit mode to telehealth" or "update reason to demo"
# Captures field name and new value from the user input
_CORRECTION = re.compile(
    r"^(?:change|update)\s+(?P<field>[\w -]+?)\s+to\s+(?P<value>.+)$",
    re.IGNORECASE,
)


class IntakeAssistant:
    """Collects synthetic visit details and presents them for user review."""

    def __init__(self) -> None:
        # Dictionary to store collected answers: {"visit_type": "Follow-up", "reason": "...", etc}
        self.values: dict[str, str] = {}
        # Flag: True when summary is displayed and user is reviewing it
        self.awaiting_review = False
        # Flag: True when user confirms the summary (end state for this demo)
        self.reviewed = False

    def start(self) -> str:
        """Return welcome message and first question (visit type)."""
        return (
            "Welcome to the synthetic patient intake demo. Do not enter real "
            "patient information. "
            f"{FIELD_BY_KEY['visit_type'].prompt}"
        )

    def process(self, message: str) -> str:
        """Main conversation handler. Processes user input and returns appropriate response."""
        text = message.strip()
        command = text.lower()

        # Handle commands first (quit, help, restart, etc.)
        if command in {"quit", "exit"}:
            return "Goodbye."
        if command == "help":
            return self._help()
        if command in {"restart", "start over"}:
            self.values.clear()
            self.awaiting_review = False
            self.reviewed = False
            return f"Intake restarted. {FIELD_BY_KEY['visit_type'].prompt}"
        if not text:
            return self._empty_input_response()

        # Handle review-related commands
        if command in {"review", "summary"}:
            return self._review()
        if command in {"confirm", "yes"}:
            # Only allow confirmation when user is actively reviewing
            if not self.awaiting_review:
                return "There is no complete summary awaiting review. Complete the required fields first."
            self.awaiting_review = False
            self.reviewed = True
            return "Summary marked reviewed for this demo. Nothing was saved or sent."
        if command in {"no", "not yet"} and self.awaiting_review:
            # Cancel review and go back to editing
            self.awaiting_review = False
            self.reviewed = False
            return "No problem. Enter a correction as 'field: value', or type 'review' to see the summary again."

        # Enforce state rules: During review, only accept labeled input (field corrections)
        if self.awaiting_review and not self._looks_like_labeled_input(text):
            return (
                "You're reviewing the summary. Enter a correction as 'field: value', "
                "type 'review' to display it again, or type 'confirm'."
            )
        # After confirmation, only accept labeled corrections or restart command
        if self.reviewed and not self._looks_like_labeled_input(text):
            return "This intake was reviewed. Use 'restart' to begin a new synthetic intake."

        # Try to parse input as field-value pairs (supports multiple formats)
        updates, parse_error = self._parse_updates(text)
        if parse_error:
            return parse_error

        # If no labeled fields were parsed, treat as answer to next required question
        if not updates:
            if self.reviewed:
                return "This intake was reviewed. Enter a labeled correction or type 'restart'."
            next_field = self._next_missing_field()
            if next_field is None:
                return "All required details are present. Type 'review' to display the summary."
            # Auto-assign this answer to the next required field
            updates = [(next_field, text)]

        # Validate and store each field-value pair
        errors: list[str] = []
        accepted_update = False
        for field_key, raw_value in updates:
            # Validation is delegated to schema module
            canonical, error = validate_value(field_key, raw_value)
            if error:
                # Collect error but don't store invalid value
                errors.append(error)
                continue
            assert canonical is not None
            # Store the validated (normalized) value
            self.values[field_key] = canonical
            accepted_update = True

        # If we accepted any update, reset review state so user must review again
        if accepted_update:
            self.awaiting_review = False
            self.reviewed = False

        # Check what to show next
        missing = self._next_missing_field()
        if missing is not None:
            # Required fields still missing: show errors (if any) + prompt for next field
            prompt = FIELD_BY_KEY[missing].prompt
            return " ".join(errors + [prompt])

        if errors:
            # All required fields present but some updates had errors
            return " ".join(errors + ["The current valid details are unchanged. Type 'review' to inspect them."])

        # All required fields present and no errors: show review summary
        return self._render_for_review()

    def _parse_updates(self, text: str) -> tuple[list[tuple[str, str]], str | None]:
        """
        Parse user input and extract field-value pairs.
        Supports 4 formats:
        1. "change visit mode to telehealth" (correction command)
        2. "visit type: follow-up" (colon format)
        3. "reason = fictional demo" (equals format)
        4. Plain text (no label) is returned as empty updates
        
        Returns: (list of (field_key, raw_value) tuples, error message or None)
        """
        updates: list[tuple[str, str]] = []
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for line in lines:
            # Try to match correction format first
            correction = _CORRECTION.fullmatch(line)
            if correction:
                field_label = correction.group("field")
                raw_value = correction.group("value")
            elif ":" in line:
                # Colon format: split on first colon
                field_label, raw_value = line.split(":", 1)
            elif "=" in line:
                # Equals format: split on first equals
                field_label, raw_value = line.split("=", 1)
            else:
                # No label found in this line
                if len(lines) > 1:
                    # Multiple lines but one has no label: error
                    return [], "Enter each labeled field on its own line, for example 'visit mode: telehealth'."
                # Single line with no label: return empty (will be treated as answer to next field)
                return [], None

            # Normalize the field label (e.g., "visit mode" -> "visit_mode")
            field_key = normalize_field_label(field_label)
            if field_key is None:
                # Unknown field name
                return [], f"'{field_label.strip()}' is not a recognized field. Type 'help' to see field names."
            updates.append((field_key, raw_value.strip()))

        return updates, None

    def _next_missing_field(self) -> str | None:
        """Find and return the first required field that hasn't been filled yet, or None if all complete."""
        return next((field for field in REQUIRED_FIELDS if field not in self.values), None)

    def _review(self) -> str:
        """Guard-checked entry to review mode. Only show summary if all required fields are present."""
        missing = self._next_missing_field()
        if missing is not None:
            # Can't review if required fields are missing
            return f"Cannot show a complete summary yet. {FIELD_BY_KEY[missing].prompt}"
        # All required fields present: render and display the summary
        return self._render_for_review()

    def _render_for_review(self) -> str:
        """Format and display the intake summary. Set awaiting_review flag to enforce review-mode rules."""
        self.awaiting_review = True
        return (
            f"{render_summary(self.values)}\n"
            "Check the details. Enter a correction as 'field: value', type "
            "'review' to see this summary again, or 'confirm' to mark it reviewed."
        )

    def _empty_input_response(self) -> str:
        """Provide context-aware help when user provides no input (empty or whitespace only)."""
        missing = self._next_missing_field()
        if missing is not None:
            # Required field is missing: prompt for it
            return f"Please enter a value. {FIELD_BY_KEY[missing].prompt}"
        if self.awaiting_review:
            # User is reviewing: guide them through review options
            return "Please enter a correction, type 'review', or type 'confirm'."
        # In collection mode: remind them of commands they can use
        return "Please enter a labeled correction or type 'review', 'restart', or 'help'."

    @staticmethod
    def _looks_like_labeled_input(text: str) -> bool:
        """Check if input contains a field label (colon, equals, or correction command format)."""
        return ":" in text or "=" in text or _CORRECTION.fullmatch(text) is not None

    @staticmethod
    def _help() -> str:
        """Display available fields and input formats to guide the user."""
        # Build comma-separated list of all field names from the schema
        fields = ", ".join(field.label.lower() for field in FIELD_SPECS)
        return (
            f"Required fields: visit type, reason, and visit mode. Optional field: duration. "
            f"Recognized fields: {fields}. Use 'field: value' or 'change field to value'. "
            "Use invented text only; commands are review, confirm, restart, help, and quit."
        )
