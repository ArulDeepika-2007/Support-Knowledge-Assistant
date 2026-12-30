"""Packaged Task 4 demonstration of the approved grounded assistant."""
import argparse
import csv
from dataclasses import asdict
import json
from pathlib import Path

from knowledge_base import ABSTAIN_ANSWER, load_knowledge_base
from support_assistant import handle_kb_query
from task3_evaluate import validation_cases

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "task4_data" / "practice-data.csv"
OUT = ROOT / "task4_evidence"
COLUMNS = ("test_id", "test_case", "expected", "observed", "pass_fail", "evidence")


def load_demo_records():
    return load_knowledge_base(DATA)


def run_demo(records):
    """Use supplied questions and the existing empty-input fallback."""
    examples = [
        ("Supported answer", next(r for r in records if r.expected_action == "answer")),
        ("Route to support", next(r for r in records if r.expected_action == "route to support")),
        ("Unknown request", next(r for r in records if r.expected_action == "abstain")),
        ("Empty input", None),
    ]
    rows = []
    for title, record in examples:
        query = record.question if record else ""
        expected_action = record.expected_action if record else "abstain"
        expected_answer = record.reference_answer if record else ABSTAIN_ANSWER
        result = handle_kb_query(query, records=records)
        citation_ok = (result.case_id is None and not result.matching_case_ids) if record is None else (
            result.case_id in result.matching_case_ids and record.case_id in result.matching_case_ids
        )
        passed = (result.action == expected_action and result.answer == expected_answer and citation_ok)
        rows.append({
            "scenario": title, "query": query,
            "expected_action": expected_action, "expected_answer": expected_answer,
            "observed": asdict(result), "citation_ok": citation_ok,
            "pass_fail": "PASS" if passed else "FAIL",
        })
    return rows


def demo_log(rows):
    lines = ["SWYNEX Task 4 — full-reference demo", "Synthetic local practice data", ""]
    for row in rows:
        result = row["observed"]
        lines.extend([
            row["scenario"] + " [" + row["pass_fail"] + "]",
            "Query: " + repr(row["query"]),
            "Action: " + result["action"],
            "Answer: " + result["answer"],
            "Evidence case ID: " + (result["case_id"] or "none"),
            "Matching case IDs: " + (", ".join(result["matching_case_ids"]) or "none"),
            "Similarity: " + str(result["score"]),
            "Reason: " + result["reason"], "",
        ])
    return "\n".join(lines)


def write_outputs(output_dir, demo, validation):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "demo.log").write_text(demo_log(demo), encoding="utf-8")
    with (output_dir / "validation.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        for row in validation:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v
                             for k, v in row.items()})
    demo_passed = sum(r["pass_fail"] == "PASS" for r in demo)
    validation_passed = sum(r["pass_fail"] == "PASS" for r in validation)
    lines = [
        "# SWYNEX Task 4 — Demo and evaluation report", "",
        "## Setup and reproduction", "",
        "Use Python 3.9 or later and the standard library. From the repository root run", "",
        "    python task4_demo.py",
        "    python -m unittest test_task4_demo.py -v", "",
        "The demo writes demo.log, validation.csv and evaluation_report.md in task4_evidence/.",
        "Use python task4_demo.py --output-dir PATH to write results to another folder.", "",
        "## Input and workflow", "",
        "task4_data/practice-data.csv is a separate copy of the supplied synthetic practice CSV.",
        "Its five fields are case_id (text ID), intent (category), question (text),",
        "reference_answer (text) and expected_action (action label). No units apply.",
        "The existing data/ directory retains the dictionary, mock input and validation template.",
        "The demo loads the working copy with the approved Task 2 loader, calls handle_kb_query(),",
        "and records actions, answers, citations and fallback reasons. It uses the Task 3",
        "full-reference validation cases and the supplied template columns.", "",
        "## Observed results", "",
        f"Demo scenarios: {demo_passed}/{len(demo)} passed.",
        f"Full-reference validation: {validation_passed}/{len(validation)} passed.", "",
        "| Demo scenario | Observed action | Case ID | Result |",
        "|---|---|---|---|",
    ]
    for row in demo:
        result = row["observed"]
        lines.append(f"| {row['scenario']} | {result['action']} | {result['case_id'] or 'none'} | {row['pass_fail']} |")
    lines.extend(["", "### Validation cases", "",
                  "| ID | Scenario | Result |", "|---|---|---|"])
    for row in validation:
        lines.append(f"| {row['test_id']} | {row['test_case']} | {row['pass_fail']} |")
    lines.extend([
        "", "Expected and observed values and evidence are recorded in validation.csv.",
        "The demo transcript is in demo.log. These are full-reference checks, not held-out accuracy.",
        "Task 3's grouped holdout results remain in task3_evidence/.", "",
        "## Assumptions and limitations", "",
        "- All inputs are supplied synthetic practice records. The 24 rows contain three distinct questions.",
        "- Retrieval uses the existing lexical similarity threshold and first-record tie resolution.",
        "- Unmatched or empty input abstains. A matched abstain record also returns its supplied fallback.",
        "- Routing is a recommendation. No real support ticket or account operation is performed.",
        "- The small repeated dataset cannot establish performance on unfamiliar questions.",
        "- The demo verifies reference text, action and citation IDs for the selected examples.", "",
    ])
    (output_dir / "evaluation_report.md").write_text("\n".join(lines), encoding="utf-8")
    return demo_passed == len(demo) and validation_passed == len(validation)


def main():
    parser = argparse.ArgumentParser(description="Run the local Task 4 demo and validation")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    records = load_demo_records()
    demo = run_demo(records)
    validation = validation_cases(records)
    ok = write_outputs(args.output_dir, demo, validation)
    print(demo_log(demo))
    print("Validation:", sum(r["pass_fail"] == "PASS" for r in validation), "/", len(validation))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
