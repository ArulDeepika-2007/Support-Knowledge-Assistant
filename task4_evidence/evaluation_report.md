# SWYNEX Task 4 — Demo and evaluation report

## Setup and reproduction

Use Python 3.9 or later and the standard library. From the repository root run

    python task4_demo.py
    python -m unittest test_task4_demo.py -v

The demo writes demo.log, validation.csv and evaluation_report.md in task4_evidence/.
Use python task4_demo.py --output-dir PATH to write results to another folder.

## Input and workflow

task4_data/practice-data.csv is a separate copy of the supplied synthetic practice CSV.
Its five fields are case_id (text ID), intent (category), question (text),
reference_answer (text) and expected_action (action label). No units apply.
The existing data/ directory retains the dictionary, mock input and validation template.
The demo loads the working copy with the approved Task 2 loader, calls handle_kb_query(),
and records actions, answers, citations and fallback reasons. It uses the Task 3
full-reference validation cases and the supplied template columns.

## Observed results

Demo scenarios: 4/4 passed.
Full-reference validation: 3/3 passed.

| Demo scenario | Observed action | Case ID | Result |
|---|---|---|---|
| Supported answer | answer | CASE-0001 | PASS |
| Route to support | route to support | CASE-0002 | PASS |
| Unknown request | abstain | CASE-0003 | PASS |
| Empty input | abstain | none | PASS |

### Validation cases

| ID | Scenario | Result |
|---|---|---|
| T01 | Normal input | PASS |
| T02 | Missing or empty input | PASS |
| T03 | Constraint violation | PASS |

Expected and observed values and evidence are recorded in validation.csv.
The demo transcript is in demo.log. These are full-reference checks, not held-out accuracy.
Task 3's grouped holdout results remain in task3_evidence/.

## Assumptions and limitations

- All inputs are supplied synthetic practice records. The 24 rows contain three distinct questions.
- Retrieval uses the existing lexical similarity threshold and first-record tie resolution.
- Unmatched or empty input abstains. A matched abstain record also returns its supplied fallback.
- Routing is a recommendation. No real support ticket or account operation is performed.
- The small repeated dataset cannot establish performance on unfamiliar questions.
- The demo verifies reference text, action and citation IDs for the selected examples.
