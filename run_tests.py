"""
Validation Script for Support Knowledge Assistant (Simulated)
=============================================================
Reads the 10 simulated test cases from 'test_cases.csv', runs each query
through the support assistant, and compares the predicted intent against
the expected intent.
"""

import csv
import sys
from pathlib import Path

from support_assistant import UNKNOWN_INTENT, handle_query


def run_validation(csv_path: Path) -> int:
    """
    Execute all test cases in the given CSV file and print a summary report.
    Returns 0 if all test cases pass, or 1 if any test case fails.
    """
    if not csv_path.exists():
        print(f"Error: Test file not found at {csv_path}")
        return 1

    total = 0
    passed = 0

    print("=" * 72)
    print("Running Validation Tests: Support Knowledge Assistant (Simulated)")
    print("=" * 72)

    with csv_path.open(mode="r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            total += 1
            test_id = row["test_id"].strip()
            query = row["query"].strip()
            expected_intent = row["expected_intent"].strip()

            predicted_intent, response = handle_query(query)

            # Check both intent accuracy and that a response was generated
            has_response = bool(response and response.strip())
            expected_tag = f"[{expected_intent}]"
            response_matches_tag = expected_tag in response

            is_pass = (
                predicted_intent == expected_intent
                and has_response
                and (expected_intent == UNKNOWN_INTENT or response_matches_tag)
            )

            status = "PASS" if is_pass else "FAIL"
            if is_pass:
                passed += 1

            print(f"[{status}] {test_id}: \"{query}\"")
            print(f"       Expected: {expected_intent} | Predicted: {predicted_intent}")
            if not is_pass:
                print(f"       Response preview: {response[:80]!r}")

    print("-" * 72)
    accuracy = (passed / total * 100) if total > 0 else 0.0
    print(f"Summary: {passed}/{total} test cases passed ({accuracy:.1f}% accuracy)")
    print("=" * 72)

    return 0 if passed == total and total > 0 else 1


if __name__ == "__main__":
    # Resolve test_cases.csv relative to this script's folder
    project_dir = Path(__file__).resolve().parent
    test_csv = project_dir / "test_cases.csv"
    sys.exit(run_validation(test_csv))
