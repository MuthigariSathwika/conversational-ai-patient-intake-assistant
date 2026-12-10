"""Review-only rendering for collected intake values."""

from .schema import FIELD_BY_KEY


def render_summary(values: dict[str, str]) -> str:
    lines = ["Intake summary for review:"]
    for key in ("visit_type", "reason", "visit_mode", "duration"):
        spec = FIELD_BY_KEY[key]
        value = values.get(key)
        if value is not None:
            lines.append(f"  {spec.label}: {value}")
        elif key == "duration":
            lines.append(f"  {spec.label}: Not provided")
    return "\n".join(lines)
