"""Run the repository's Task 1 and Task 2 suites and record observed evidence."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys

from support_assistant import handle_kb_query

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "task2_evidence"


def redact_repository_path(text):
    """Replace local repository paths in published logs with a portable marker."""
    root = str(ROOT)
    for spelling in (root.replace(chr(92), chr(92) * 2), root, ROOT.as_posix()):
        text = text.replace(spelling, "<repo>")
    return text


def main():
    OUT.mkdir(exist_ok=True)
    suites = [
        ("task1", ["run_tests.py"]),
        ("task2_unit", ["-m", "unittest", "test_knowledge_base.py", "-v"]),
        ("task2_validation", ["run_task2_validation.py"]),
    ]
    failed = False
    for name, args in suites:
        run = subprocess.run([sys.executable, "-B", *args], cwd=ROOT,
                             capture_output=True, text=True, encoding="utf-8")
        (OUT / f"{name}.log").write_text(
            f"Command: python -B {' '.join(args)}\nExit code: {run.returncode}\n"
            f"Local repository paths, if present, are redacted as <repo>.\n"
            f"--- stdout ---\n{redact_repository_path(run.stdout)}\n"
            f"--- stderr ---\n{redact_repository_path(run.stderr)}", encoding="utf-8")
        print(f"{name}: exit {run.returncode}")
        failed |= run.returncode != 0

    records = json.loads((ROOT / "data" / "mock-input.json").read_text(encoding="utf-8-sig"))
    results = []
    for row in records:
        result = handle_kb_query(row["question"])
        passed = (result.action == row["expected_action"] and result.intent == row["intent"]
                  and result.answer == row["reference_answer"]
                  and row["case_id"] in result.matching_case_ids)
        results.append({"case_id": row["case_id"], "expected": {
            "action": row["expected_action"], "intent": row["intent"],
            "answer": row["reference_answer"]}, "observed": asdict(result),
            "pass_fail": "PASS" if passed else "FAIL"})
    (OUT / "mock_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    passed = sum(row["pass_fail"] == "PASS" for row in results)
    print(f"Mock record checks: {passed}/{len(results)} passed")
    return int(failed or not results or passed != len(results))


if __name__ == "__main__":
    sys.exit(main())
