"""Review-only rendering for collected intake values.

Run the following command from the project root to see a sample summary:
    python -c "from intake_assistant.summary import render_summary; print(render_summary({'visit_type':'Follow-up','reason':'fictional wellness check','visit_mode':'Telehealth','duration':'2 weeks'}))"
"""

from .schema import FIELD_BY_KEY


def render_summary(values: dict[str, str]) -> str:
    # Turn the collected answers into a readable summary in a fixed order.
    lines = ["Intake summary for review:"]
    for key in ("visit_type", "reason", "visit_mode", "duration"):
        spec = FIELD_BY_KEY[key]
        value = values.get(key)
        if value is not None:
            lines.append(f"  {spec.label}: {value}")
        elif key == "duration":
            # when the user has not entered a duration.
            lines.append(f"  {spec.label}: Not provided")
    return "\n".join(lines)
