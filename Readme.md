# Conversational AI Patient Intake Assistant — Phase I

A local, task-oriented conversational demo that collects synthetic visit details,
validates inputs, and presents an intake summary for review.

**Privacy and safety:** Use only invented examples. Do not enter real names,
contact details, dates of birth, medical record numbers, or real health
information. The assistant is an educational prototype, not a clinical tool.

## Quick start

Requires Python 3.10 or later. No third-party packages, model downloads, or API
keys are required.

```bash
# Run the application
python3 -m intake_assistant.app

# Run tests
python3 -m unittest discover -s tests -v
```

## Project structure

- `intake_assistant/` — application package
  - `schema.py` — field definitions and validation
  - `dialogue.py` — conversation state and flow
  - `summary.py` — review summary rendering
  - `app.py` — CLI entry point
  - `__init__.py` — package exports
- `tests/` — functional tests per module
  - `test_schema.py` — schema and validation tests
  - `test_dialogue.py` — dialogue and correction tests
  - `test_summary.py` — summary rendering tests
  - `test_app.py` — CLI and integration tests
  - `__init__.py` — test package marker
- `requirements.txt` — Python 3.10+ only; no third-party dependencies
- `.gitignore` — ignores Python caches and OS metadata

## Example conversation

```
Assistant: Welcome to the synthetic patient intake demo. Do not enter real patient information. What type of visit is this: new concern, follow-up, or routine check-up?
You: follow-up
Assistant: In a few words, what is the reason for the visit? Use invented demonstration text only.
You: fictional wellness follow-up
Assistant: What is your preferred visit mode: in-person or telehealth?
You: telehealth
Assistant: Intake summary for review:
  Visit type: Follow-up
  Reason for visit: fictional wellness follow-up
  Preferred visit mode: Telehealth
  Duration: Not provided
Check the details. Enter a correction as 'field: value', type 'review' to see this summary again, or 'confirm' to mark it reviewed.
You: confirm
Assistant: Summary marked reviewed for this demo. Nothing was saved or sent.
```

## Commands

- `review` or `summary` — display the intake summary when all required fields are present
- `confirm` or `yes` — mark the summary reviewed for this demo only
- `no` or `not yet` — cancel review and continue editing
- `restart` or `start over` — clear the in-memory session
- `help` — list input formats and field names
- `quit` or `exit` — exit the application

## Input formats

Provide one answer at a time when prompted, or enter labeled fields:

- `visit type: follow-up`
- `reason: routine synthetic demo`
- `visit mode: telehealth`
- `duration: 2 weeks`

Corrections use the same format or:

- `change visit mode to in-person`
- `update reason to fictional annual checkup`

## Limitations

- Handles explicit, labeled input only; no unrestricted natural language.
- Synthetic data only; not a clinical tool.
- Review-only; does not persist, transmit, authenticate, schedule, or connect to records.
- Small illustrative form; a real institution would need authorized clinical, privacy, accessibility, and records-governance review.

## Phase II

Phase II may extend this project with a reviewed intake schema, an accessible web interface, and consent-based local persistence with deletion controls. Any expansion must continue to use synthetic data unless formally authorized.

## Full assignment documentation

See [Patient_Intake_Assistant_Phase_I_Report.pdf](./Patient_Intake_Assistant_Phase_I_Report.pdf)
for the complete technical report covering scope, use cases, architecture, design choices,
evaluation metrics, test evidence, limitations, four-member contributions, and GitHub/Stream links.

## References

- Python [unittest](https://docs.python.org/3/library/unittest.html) documentation
- GitHub [ignoring files](https://docs.github.com/get-started/git-basics/ignoring-files) guide
- Course: Conversational AI (S1-26_AIMLCZG521), BITS Pilani
