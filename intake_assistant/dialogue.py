"""Multi-turn intake state, validation, corrections, and review flow."""

import re

from .schema import FIELD_BY_KEY, FIELD_SPECS, REQUIRED_FIELDS, normalize_field_label, validate_value
from .summary import render_summary


_CORRECTION = re.compile(
    r"^(?:change|update)\s+(?P<field>[\w -]+?)\s+to\s+(?P<value>.+)$",
    re.IGNORECASE,
)


class IntakeAssistant:
    """Collects synthetic visit details and presents them for user review."""

    def __init__(self) -> None:
        self.values: dict[str, str] = {}
        self.awaiting_review = False
        self.reviewed = False

    def start(self) -> str:
        return (
            "Welcome to the synthetic patient intake demo. Do not enter real "
            "patient information. "
            f"{FIELD_BY_KEY['visit_type'].prompt}"
        )

    def process(self, message: str) -> str:
        text = message.strip()
        command = text.lower()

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

        if command in {"review", "summary"}:
            return self._review()
        if command in {"confirm", "yes"}:
            if not self.awaiting_review:
                return "There is no complete summary awaiting review. Complete the required fields first."
            self.awaiting_review = False
            self.reviewed = True
            return "Summary marked reviewed for this demo. Nothing was saved or sent."
        if command in {"no", "not yet"} and self.awaiting_review:
            self.awaiting_review = False
            self.reviewed = False
            return "No problem. Enter a correction as 'field: value', or type 'review' to see the summary again."

        if self.awaiting_review and not self._looks_like_labeled_input(text):
            return (
                "You're reviewing the summary. Enter a correction as 'field: value', "
                "type 'review' to display it again, or type 'confirm'."
            )
        if self.reviewed and not self._looks_like_labeled_input(text):
            return "This intake was reviewed. Use 'restart' to begin a new synthetic intake."

        updates, parse_error = self._parse_updates(text)
        if parse_error:
            return parse_error

        if not updates:
            if self.reviewed:
                return "This intake was reviewed. Enter a labeled correction or type 'restart'."
            next_field = self._next_missing_field()
            if next_field is None:
                return "All required details are present. Type 'review' to display the summary."
            updates = [(next_field, text)]

        errors: list[str] = []
        accepted_update = False
        for field_key, raw_value in updates:
            canonical, error = validate_value(field_key, raw_value)
            if error:
                errors.append(error)
                continue
            assert canonical is not None
            self.values[field_key] = canonical
            accepted_update = True

        if accepted_update:
            self.awaiting_review = False
            self.reviewed = False

        missing = self._next_missing_field()
        if missing is not None:
            prompt = FIELD_BY_KEY[missing].prompt
            return " ".join(errors + [prompt])

        if errors:
            return " ".join(errors + ["The current valid details are unchanged. Type 'review' to inspect them."])

        return self._render_for_review()

    def _parse_updates(self, text: str) -> tuple[list[tuple[str, str]], str | None]:
        updates: list[tuple[str, str]] = []
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for line in lines:
            correction = _CORRECTION.fullmatch(line)
            if correction:
                field_label = correction.group("field")
                raw_value = correction.group("value")
            elif ":" in line:
                field_label, raw_value = line.split(":", 1)
            elif "=" in line:
                field_label, raw_value = line.split("=", 1)
            else:
                if len(lines) > 1:
                    return [], "Enter each labeled field on its own line, for example 'visit mode: telehealth'."
                return [], None

            field_key = normalize_field_label(field_label)
            if field_key is None:
                return [], f"'{field_label.strip()}' is not a recognized field. Type 'help' to see field names."
            updates.append((field_key, raw_value.strip()))

        return updates, None

    def _next_missing_field(self) -> str | None:
        return next((field for field in REQUIRED_FIELDS if field not in self.values), None)

    def _review(self) -> str:
        missing = self._next_missing_field()
        if missing is not None:
            return f"Cannot show a complete summary yet. {FIELD_BY_KEY[missing].prompt}"
        return self._render_for_review()

    def _render_for_review(self) -> str:
        self.awaiting_review = True
        return (
            f"{render_summary(self.values)}\n"
            "Check the details. Enter a correction as 'field: value', type "
            "'review' to see this summary again, or 'confirm' to mark it reviewed."
        )

    def _empty_input_response(self) -> str:
        missing = self._next_missing_field()
        if missing is not None:
            return f"Please enter a value. {FIELD_BY_KEY[missing].prompt}"
        if self.awaiting_review:
            return "Please enter a correction, type 'review', or type 'confirm'."
        return "Please enter a labeled correction or type 'review', 'restart', or 'help'."

    @staticmethod
    def _looks_like_labeled_input(text: str) -> bool:
        return ":" in text or "=" in text or _CORRECTION.fullmatch(text) is not None

    @staticmethod
    def _help() -> str:
        fields = ", ".join(field.label.lower() for field in FIELD_SPECS)
        return (
            f"Required fields: visit type, reason, and visit mode. Optional field: duration. "
            f"Recognized fields: {fields}. Use 'field: value' or 'change field to value'. "
            "Use invented text only; commands are review, confirm, restart, help, and quit."
        )
