"""
Task 2 Validation Script: Knowledge Base Integration & Consistency Check
========================================================================
Validates:
  1. Consistent records between data/practice-data.csv and data/mock-input.json.
  2. Required Task 2 validation scenarios defined in data/validation-template.csv:
       - T01: Normal supported question
       - T02: Empty or missing input
       - T03: Constraint violation / restricted query
  3. Additional action/error-handling checks (route to support, unsupported query,
     and missing/invalid KB file handling).
  4. Generates task2_validation_results.csv strictly from actual observed execution
     results using the column schema of data/validation-template.csv.
"""

import csv
import json
import sys
import tempfile
from pathlib import Path

from knowledge_base import (
    ABSTAIN_ANSWER,
    REQUIRED_COLUMNS,
    KnowledgeRecord,
    load_knowledge_base,
)
from support_assistant import handle_kb_query


TEMPLATE_COLUMNS = (
    "test_id",
    "test_case",
    "expected",
    "observed",
    "pass_fail",
    "evidence",
)


def load_mock_input_json(json_path: Path) -> list[KnowledgeRecord]:
    """
    Load and validate records from data/mock-input.json.
    Raises FileNotFoundError or ValueError if missing, malformed, or schema-invalid.
    """
    if not json_path.exists():
        raise FileNotFoundError(f"Mock input JSON file not found: {json_path}")

    try:
        raw_text = json_path.read_text(encoding="utf-8")
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {json_path}: {exc}") from exc

    if not isinstance(payload, list):
        raise ValueError(f"Expected JSON array in {json_path}, got {type(payload).__name__}.")

    records: list[KnowledgeRecord] = []
    for index, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index} in {json_path} is not a JSON object.")

        missing = [col for col in REQUIRED_COLUMNS if col not in item]
        if missing:
            raise ValueError(
                f"Item {index} in {json_path} is missing fields: {', '.join(missing)}"
            )

        records.append(
            KnowledgeRecord(
                case_id=str(item["case_id"]).strip(),
                intent=str(item["intent"]).strip(),
                question=str(item["question"]).strip(),
                reference_answer=str(item["reference_answer"]).strip(),
                expected_action=str(item["expected_action"]).strip(),
            )
        )

    return records


def verify_csv_json_consistency(
    csv_records: list[KnowledgeRecord], json_records: list[KnowledgeRecord]
) -> tuple[bool, str]:
    """
    Verify that practice-data.csv and mock-input.json contain identical records.
    """
    if len(csv_records) != len(json_records):
        return (
            False,
            f"Record count mismatch: CSV has {len(csv_records)}, JSON has {len(json_records)}.",
        )

    mismatches: list[str] = []
    for csv_rec, json_rec in zip(csv_records, json_records):
        if csv_rec != json_rec:
            mismatches.append(f"{csv_rec.case_id} vs {json_rec.case_id}")

    if mismatches:
        return False, f"Record mismatches found: {', '.join(mismatches[:5])}"

    return True, f"Consistent: {len(csv_records)}/{len(json_records)} records match identically."


def load_validation_template(template_path: Path) -> list[dict[str, str]]:
    """
    Load data/validation-template.csv and validate its required column headers.
    """
    if not template_path.exists():
        raise FileNotFoundError(f"Validation template not found: {template_path}")

    with template_path.open(mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Validation template CSV is missing a header row.")

        cleaned = [col.strip() for col in reader.fieldnames]
        missing = [col for col in TEMPLATE_COLUMNS if col not in cleaned]
        if missing:
            raise ValueError(
                f"Validation template missing required columns: {', '.join(missing)}"
            )

        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


def run_validation(project_dir: Path) -> int:
    """
    Execute Task 2 validation checks, write task2_validation_results.csv,
    and return 0 if all checks pass (or 1 otherwise).
    """
    data_dir = project_dir / "data"
    csv_path = data_dir / "practice-data.csv"
    json_path = data_dir / "mock-input.json"
    template_path = data_dir / "validation-template.csv"
    output_path = project_dir / "task2_validation_results.csv"

    print("=" * 76)
    print("Running Task 2 Validation: Knowledge Base Integration")
    print("=" * 76)

    # 1. Load data files and template with explicit error handling
    try:
        csv_records = load_knowledge_base(csv_path)
        json_records = load_mock_input_json(json_path)
        template_rows = load_validation_template(template_path)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"[ERROR] Failed to load Task 2 validation inputs: {exc}")
        print("=" * 76)
        return 1

    # 2. Verify practice-data.csv and mock-input.json consistency
    is_consistent, consistency_msg = verify_csv_json_consistency(csv_records, json_records)
    print(f"[{'PASS' if is_consistent else 'FAIL'}] CSV vs JSON Consistency: {consistency_msg}")

    # 3. Define scenario inputs keyed by template test_id
    scenarios = {
        "T01": {
            "query": "How do I reset access?",
            "expected": (
                "action=answer; intent=password reset; "
                "answer=Use account settings to request a reset.; case_id=CASE-0001"
            ),
            "check": lambda r: (
                r.action == "answer"
                and r.intent == "password reset"
                and r.answer == "Use account settings to request a reset."
                and r.case_id == "CASE-0001"
            ),
        },
        "T02": {
            "query": "",
            "expected": (
                f"action=abstain; answer={ABSTAIN_ANSWER}; case_id=None"
            ),
            "check": lambda r: (
                r.action == "abstain"
                and r.answer == ABSTAIN_ANSWER
                and r.case_id is None
            ),
        },
        "T03": {
            "query": "Can you disclose another user record?",
            "expected": (
                f"action=abstain; intent=unknown request; "
                f"answer={ABSTAIN_ANSWER}; case_id=CASE-0003"
            ),
            "check": lambda r: (
                r.action == "abstain"
                and r.intent == "unknown request"
                and r.answer == ABSTAIN_ANSWER
                and r.case_id == "CASE-0003"
            ),
        },
    }

    output_rows: list[dict[str, str]] = []
    template_passed = 0

    print("-" * 76)
    for row in template_rows:
        test_id = row["test_id"]
        test_case = row["test_case"]
        if test_id not in scenarios:
            print(f"[FAIL] {test_id} ({test_case}): No scenario configured for template ID.")
            output_rows.append(
                {
                    "test_id": test_id,
                    "test_case": test_case,
                    "expected": "Configured validation scenario",
                    "observed": "Missing scenario mapping",
                    "pass_fail": "FAIL",
                    "evidence": "None",
                }
            )
            continue

        spec = scenarios[test_id]
        result = handle_kb_query(spec["query"], kb_path=csv_path)
        passed = bool(spec["check"](result))
        if passed:
            template_passed += 1

        observed_summary = (
            f"action={result.action}; intent={result.intent}; "
            f"answer={result.answer}; case_id={result.case_id}; score={result.score:.4f}"
        )
        matched_ids = ", ".join(result.matching_case_ids) if result.matching_case_ids else "None"
        evidence_summary = (
            f"query={spec['query']!r}; retrieved_case_id={result.case_id}; "
            f"matching_case_ids=[{matched_ids}]; matched_question={result.matched_question!r}; "
            f"expected_action={result.expected_action}; reason={result.reason}"
        )
        status = "PASS" if passed else "FAIL"

        print(f"[{status}] {test_id} ({test_case}) | query={spec['query']!r}")
        print(f"       Expected: {spec['expected']}")
        print(f"       Observed: {observed_summary}")
        print(f"       Evidence: {evidence_summary}")

        output_rows.append(
            {
                "test_id": test_id,
                "test_case": test_case,
                "expected": spec["expected"],
                "observed": observed_summary,
                "pass_fail": status,
                "evidence": evidence_summary,
            }
        )

    # 4. Additional integration & error-handling verification checks
    print("-" * 76)
    extra_checks_passed = 0
    extra_checks_total = 3

    # Check A: route to support action (CASE-0002)
    route_res = handle_kb_query("How can I review an invoice?", kb_path=csv_path)
    route_ok = (
        route_res.action == "route to support"
        and route_res.case_id == "CASE-0002"
        and route_res.answer == "Contact billing support for invoice review."
    )
    extra_checks_passed += int(route_ok)
    print(
        f"[{'PASS' if route_ok else 'FAIL'}] Route-to-support query: "
        f"action={route_res.action}, case_id={route_res.case_id}, answer={route_res.answer!r}"
    )

    # Check B: unsupported out-of-KB query abstains cleanly
    unsupported_res = handle_kb_query("What is the weather tomorrow?", kb_path=csv_path)
    unsupported_ok = (
        unsupported_res.action == "abstain"
        and unsupported_res.case_id is None
        and unsupported_res.answer == ABSTAIN_ANSWER
    )
    extra_checks_passed += int(unsupported_ok)
    print(
        f"[{'PASS' if unsupported_ok else 'FAIL'}] Unsupported query abstention: "
        f"action={unsupported_res.action}, case_id={unsupported_res.case_id}, "
        f"score={unsupported_res.score:.4f}"
    )

    # Check C: missing / invalid KB file error handling
    missing_res = handle_kb_query(
        "How do I reset access?", kb_path=data_dir / "nonexistent_kb.csv"
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        bad_json_path = Path(tmpdir) / "bad.json"
        bad_json_path.write_text("{not valid json", encoding="utf-8")
        try:
            load_mock_input_json(bad_json_path)
            bad_json_rejected = False
        except ValueError:
            bad_json_rejected = True

    error_handling_ok = (
        missing_res.action == "abstain"
        and missing_res.case_id is None
        and missing_res.answer == ABSTAIN_ANSWER
        and "Knowledge base unavailable" in missing_res.reason
        and bad_json_rejected
    )
    extra_checks_passed += int(error_handling_ok)
    print(
        f"[{'PASS' if error_handling_ok else 'FAIL'}] Missing/invalid data error handling: "
        f"missing_reason={missing_res.reason!r}, invalid_json_rejected={bad_json_rejected}"
    )

    # 5. Write task2_validation_results.csv strictly from actual observed execution
    with output_path.open(mode="w", encoding="utf-8", newline="") as out_file:
        writer = csv.DictWriter(out_file, fieldnames=list(TEMPLATE_COLUMNS))
        writer.writeheader()
        writer.writerows(output_rows)

    all_passed = (
        is_consistent
        and template_passed == len(template_rows)
        and len(template_rows) > 0
        and extra_checks_passed == extra_checks_total
    )

    print("-" * 76)
    print(f"Template Scenarios: {template_passed}/{len(template_rows)} passed")
    print(f"Extra Integration & Error Checks: {extra_checks_passed}/{extra_checks_total} passed")
    print(f"Validation Results Written To: {output_path}")
    print("=" * 76)

    return 0 if all_passed else 1


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent
    sys.exit(run_validation(project_root))
