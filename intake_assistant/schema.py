"""
File: schema.py

Purpose:
This file defines the field specifications and input validation rules for the
Patient Intake Assistant. It provides canonical field names, prompts, labels,
choice values, aliases, length limits, and validation behavior.

Command to run this file from the project root:
This file is part of the application and is imported by other modules. To run
the complete intake assistant, use:
python -m intake_assistant.app

Expected result:
The module supplies validated, canonical field values to the intake flow.
It rejects empty values, unsupported choices, excessively long text, and
unsupported control characters.
"""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class FieldSpec:
    key: str
    label: str
    prompt: str
    required: bool
    choices: tuple[str, ...] = ()
    max_length: int = 240


FIELD_SPECS = (
    FieldSpec(
        key="visit_type",
        label="Visit type",
        prompt="What type of visit is this: new concern, follow-up, or routine check-up?",
        required=True,
        choices=("New concern", "Follow-up", "Routine check-up"),
        max_length=40,
    ),
    FieldSpec(
        key="reason",
        label="Reason for visit",
        prompt="In a few words, what is the reason for the visit? Use invented demonstration text only.",
        required=True,
        max_length=240,
    ),
    FieldSpec(
        key="visit_mode",
        label="Preferred visit mode",
        prompt="What is your preferred visit mode: in-person or telehealth?",
        required=True,
        choices=("In-person", "Telehealth"),
        max_length=40,
    ),
    FieldSpec(
        key="duration",
        label="Duration",
        prompt="",
        required=False,
        max_length=80,
    ),
)

FIELD_BY_KEY = {field.key: field for field in FIELD_SPECS}
REQUIRED_FIELDS = tuple(field.key for field in FIELD_SPECS if field.required)

_CHOICE_ALIASES = {
    "visit_type": {
        "new": "New concern",
        "new concern": "New concern",
        "first visit": "New concern",
        "followup": "Follow-up",
        "follow-up": "Follow-up",
        "follow up": "Follow-up",
        "return visit": "Follow-up",
        "routine": "Routine check-up",
        "routine checkup": "Routine check-up",
        "routine check-up": "Routine check-up",
        "checkup": "Routine check-up",
        "check-up": "Routine check-up",
    },
    "visit_mode": {
        "in person": "In-person",
        "in-person": "In-person",
        "inperson": "In-person",
        "telehealth": "Telehealth",
        "virtual": "Telehealth",
        "video": "Telehealth",
    },
}


def normalize_field_label(label: str) -> str | None:
    normalized = re.sub(r"[\s_-]+", " ", label.strip().lower())
    aliases = {
        "visit type": "visit_type",
        "type": "visit_type",
        "reason": "reason",
        "reason for visit": "reason",
        "visit reason": "reason",
        "visit mode": "visit_mode",
        "mode": "visit_mode",
        "preferred visit mode": "visit_mode",
        "duration": "duration",
    }
    return aliases.get(normalized)


def validate_value(field_key: str, raw_value: str) -> tuple[str | None, str | None]:
    """Return a canonical value and no error, or no value and an error message."""
    spec = FIELD_BY_KEY.get(field_key)
    if spec is None:
        return None, "That field is not part of this intake form."

    value = raw_value.strip()
    if not value:
        return None, f"{spec.label} cannot be empty."
    if len(value) > spec.max_length:
        return None, f"{spec.label} must be {spec.max_length} characters or fewer."
    if any(ord(character) < 32 and character not in "\t" for character in value):
        return None, f"{spec.label} contains unsupported control characters."

    if spec.choices:
        normalized = re.sub(r"\s+", " ", value.lower()).strip()
        canonical = _CHOICE_ALIASES[field_key].get(normalized)
        if canonical is None:
            choices = ", ".join(spec.choices)
            return None, f"Choose one of: {choices}."
        return canonical, None

    return value, None
