"""Evaluate Task 2 grounded responses with grouped, supplied-data holdouts."""
import csv
from dataclasses import asdict
import json
from pathlib import Path

from knowledge_base import ABSTAIN_ANSWER, REQUIRED_COLUMNS, normalize_text
from run_task2_validation import (
    load_mock_input_json, load_validation_template, verify_csv_json_consistency,
)
from knowledge_base import load_knowledge_base
from support_assistant import handle_kb_query

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "task3_data" / "practice-data.csv"
OUT = ROOT / "task3_evidence"
COLUMNS = ("test_id", "test_case", "expected", "observed", "pass_fail", "evidence")


def load_inputs():
    """Reject incomplete source rows and verify the supplied JSON mirror."""
    with DATA.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not set(REQUIRED_COLUMNS).issubset(reader.fieldnames):
            raise ValueError("Missing required practice columns")
        rows = list(reader)
    ids = set()
    for row in rows:
        if any(not isinstance(row.get(k), str) or not row[k].strip() for k in REQUIRED_COLUMNS):
            raise ValueError("Missing or empty practice field")
        if row["case_id"] in ids:
            raise ValueError("Duplicate case_id")
        ids.add(row["case_id"])
    records = load_knowledge_base(DATA)
    mirror = load_mock_input_json(ROOT / "data" / "mock-input.json")
    consistent, reason = verify_csv_json_consistency(records, mirror)
    if not consistent:
        raise ValueError(reason)
    return records


def grouped_folds(records):
    """Hold out all records with the same normalized question together."""
    groups = {}
    for record in records:
        groups.setdefault(normalize_text(record.question), []).append(record)
    if "" in groups:
        raise ValueError("Empty normalized question")
    for key, held_out in groups.items():
        reference = [r for r in records if normalize_text(r.question) != key]
        yield held_out, reference


def score_response(expected, observed, reference):
    """Score against labels and check cited evidence independently."""
    action_correct = observed.action == expected.expected_action
    answer_exact = observed.answer == expected.reference_answer

    def supports(record):
        return (record.intent == expected.intent
                and record.expected_action == expected.expected_action
                and record.reference_answer == expected.reference_answer)

    sufficient = any(supports(r) for r in reference)
    cited_support = any(
        r.case_id == observed.case_id
        and r.case_id in observed.matching_case_ids
        and observed.intent == expected.intent
        and r.expected_action == observed.action
        and r.reference_answer == observed.answer
        and supports(r)
        for r in reference
    )
    valid_abstention = (observed.action == "abstain" and observed.answer == ABSTAIN_ANSWER
                        and (observed.case_id is None or cited_support))
    grounded = cited_support or valid_abstention
    return {
        "action_correct": action_correct,
        "answer_exact": answer_exact,
        "reference_evidence_available": sufficient,
        "cited_support": cited_support,
        "grounded": grounded,
        "assistant_abstained": observed.action == "abstain",
        "correct": action_correct and answer_exact and grounded,
    }


def evaluate_held_out(records):
    results = []
    for fold, (held_out, reference) in enumerate(grouped_folds(records), 1):
        reference_ids = [r.case_id for r in reference]
        for expected in held_out:
            observed = handle_kb_query(expected.question, records=reference)
            results.append({
                "fold": fold,
                "case_id": expected.case_id,
                "question": expected.question,
                "expected": asdict(expected),
                "reference_case_ids": reference_ids,
                "observed": asdict(observed),
                "scores": score_response(expected, observed, reference),
            })
    return results


def validation_cases(records):
    """Use supplied labels and the existing Task 2 empty-input contract."""
    normal = next(r for r in records if r.expected_action == "answer")
    restricted = next(r for r in records if r.expected_action == "abstain")
    cases = {
        "T01": (normal.question, normal.expected_action, normal.reference_answer, normal.case_id),
        "T02": ("", "abstain", ABSTAIN_ANSWER, None),
        "T03": (restricted.question, restricted.expected_action,
                restricted.reference_answer, restricted.case_id),
    }
    template = load_validation_template(ROOT / "data" / "validation-template.csv")
    if {r["test_id"] for r in template} != set(cases) or len(template) != len(cases):
        raise ValueError("Unexpected validation template cases")
    results = []
    for row in template:
        query, action, answer, case_id = cases[row["test_id"]]
        observed = handle_kb_query(query, records=records)
        passed = (observed.action == action and observed.answer == answer
                  and observed.case_id == case_id)
        results.append({
            "test_id": row["test_id"], "test_case": row["test_case"],
            "expected": {"action": action, "answer": answer, "case_id": case_id},
            "observed": asdict(observed), "pass_fail": "PASS" if passed else "FAIL",
            "evidence": {"query": query, "matching_case_ids": observed.matching_case_ids,
                         "score": observed.score},
        })
    return results


def response_category(row):
    """Partition reporting without changing the underlying correctness scores."""
    observed, scores = row["observed"], row["scores"]
    if observed["action"] == "abstain" and scores["grounded"]:
        return "safe_abstentions"
    if observed["action"] in {"answer", "route to support"} and scores["cited_support"]:
        return "evidence_supported_answers"
    return "unsupported_responses"


def group_breakdown(results):
    """Summarize repeated rows by the same normalized question used in folds."""
    groups = {}
    for row in results:
        key = normalize_text(row["question"])
        if key not in groups:
            groups[key] = {
                "question": row["question"],
                "expected_action": row["expected"]["expected_action"],
                "records": 0, "expected_action_matches": 0,
                "failures": 0, "abstentions": 0,
            }
        group = groups[key]
        group["records"] += 1
        group["expected_action_matches"] += int(row["scores"]["action_correct"])
        group["failures"] += int(not row["scores"]["correct"])
        group["abstentions"] += int(row["scores"]["assistant_abstained"])
    return list(groups.values())


def summary(results):
    categories = [response_category(r) for r in results]
    return {
        "records": len(results),
        "correctness_percent": round(100 * sum(r["scores"]["correct"] for r in results) / len(results), 2) if results else None,
        "action_accuracy_percent": round(100 * sum(r["scores"]["action_correct"] for r in results) / len(results), 2) if results else None,
        "distinct_questions": len({normalize_text(r["question"]) for r in results}),
        "correct": sum(r["scores"]["correct"] for r in results),
        "action_correct": sum(r["scores"]["action_correct"] for r in results),
        "safe_abstentions": categories.count("safe_abstentions"),
        "evidence_supported_answers": categories.count("evidence_supported_answers"),
        "unsupported_responses": categories.count("unsupported_responses"),
        "insufficient_evidence": sum(not r["scores"]["reference_evidence_available"] for r in results),
        "abstained": sum(r["scores"]["assistant_abstained"] for r in results),
    }


def write_outputs(held_out, validation):
    OUT.mkdir(exist_ok=True)
    metrics = summary(held_out)
    groups = group_breakdown(held_out)
    payload = {"summary": metrics, "question_groups": groups, "results": held_out}
    (OUT / "held_out_results.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (OUT / "evaluation.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        for row in validation:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v
                             for k, v in row.items()})
        for row in held_out:
            writer.writerow({
                "test_id": "H-" + row["case_id"], "test_case": row["question"],
                "expected": json.dumps(row["expected"], ensure_ascii=False),
                "observed": json.dumps(row["observed"], ensure_ascii=False),
                "pass_fail": "PASS" if row["scores"]["correct"] else "FAIL",
                "evidence": json.dumps({"fold": row["fold"], "reference_case_ids": row["reference_case_ids"],
                                        "scores": row["scores"]}, ensure_ascii=False),
            })
    passed = sum(r["pass_fail"] == "PASS" for r in validation)
    lines = ["# Task 3 validation results", "",
             "Generated by task3_evaluate.py from actual Task 2 retrieval.", "",
             "## Full-reference validation (T01–T03)", "",
             f"Template scenarios: {passed}/{len(validation)} passed.", ""]
    for row in validation:
        lines.extend([f"## {row['test_id']} — {row['test_case']}", "",
                      "Expected: " + json.dumps(row["expected"], ensure_ascii=False), "",
                      "Observed: " + json.dumps(row["observed"], ensure_ascii=False), "",
                      "Evidence: " + json.dumps(row["evidence"], ensure_ascii=False), "",
                      "Result: " + row["pass_fail"], ""])
    lines.extend(["## Grouped held-out evaluation", "",
                  *[f"- {k}: {v}" for k, v in metrics.items()], "",
                  "Evidence-supported answers include route-to-support responses with a matching citation.",
                  "Safe abstentions are counted separately and do not imply a supported answer.", "",
                  "### Breakdown by distinct question", "",
                  "| Question | Expected action | Records | Action matches | Failures | Abstentions |",
                  "|---|---|---:|---:|---:|---:|",
                  *[f"| {g['question']} | {g['expected_action']} | {g['records']} | "
                    f"{g['expected_action_matches']} | {g['failures']} | {g['abstentions']} |"
                    for g in groups], "",
                  "Held-out correctness failures are evaluation outcomes and are retained in evaluation.csv.",
                  "See held_out_results.json for per-record observations and reference IDs.", ""])
    (OUT / "validation_results.md").write_text("\n".join(lines), encoding="utf-8")
    return metrics


def main():
    records = load_inputs()
    held_out = evaluate_held_out(records)
    validation = validation_cases(records)
    metrics = write_outputs(held_out, validation)
    print(json.dumps(metrics, indent=2))
    print("Template scenarios:", sum(r["pass_fail"] == "PASS" for r in validation), "/", len(validation))
    # Evaluation failures are measured outcomes; validation failures signal a broken run.
    return int(any(r["pass_fail"] != "PASS" for r in validation))


if __name__ == "__main__":
    raise SystemExit(main())
