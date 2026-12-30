"""Regression tests for the Task 4 packaged demo."""
import csv
from pathlib import Path
import tempfile
import unittest

from knowledge_base import ABSTAIN_ANSWER
from task3_evaluate import validation_cases
from task4_demo import load_demo_records, run_demo, write_outputs


class TestTask4Demo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_demo_records()

    def test_supported_answer_has_citation(self):
        row = run_demo(self.records)[0]
        self.assertEqual(row["observed"]["action"], "answer")
        self.assertIn(row["observed"]["case_id"], row["observed"]["matching_case_ids"])
        self.assertEqual(row["observed"]["answer"], row["expected_answer"])
        self.assertTrue(row["citation_ok"])

    def test_route_to_support(self):
        row = run_demo(self.records)[1]
        self.assertEqual(row["observed"]["action"], "route to support")
        self.assertEqual(row["pass_fail"], "PASS")

    def test_unknown_abstains(self):
        row = run_demo(self.records)[2]
        self.assertEqual(row["observed"]["action"], "abstain")
        self.assertEqual(row["observed"]["answer"], ABSTAIN_ANSWER)
        self.assertTrue(row["citation_ok"])

    def test_empty_input_fallback(self):
        row = run_demo(self.records)[3]
        self.assertEqual(row["observed"]["action"], "abstain")
        self.assertEqual(row["observed"]["answer"], ABSTAIN_ANSWER)
        self.assertIsNone(row["observed"]["case_id"])

    def test_template_validation(self):
        cases = validation_cases(self.records)
        self.assertEqual([r["test_id"] for r in cases], ["T01", "T02", "T03"])
        self.assertTrue(all(r["pass_fail"] == "PASS" for r in cases))

    def test_generated_outputs_are_reproducible(self):
        demo = run_demo(self.records)
        validation = validation_cases(self.records)
        self.assertTrue(all(r["pass_fail"] == "PASS" for r in demo))
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "first", Path(tmp) / "second"
            self.assertTrue(write_outputs(first, demo, validation))
            self.assertTrue(write_outputs(second, run_demo(self.records), validation_cases(self.records)))
            for name in ("demo.log", "validation.csv", "evaluation_report.md"):
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
            with (first / "validation.csv").open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 3)
            self.assertTrue(all(r["pass_fail"] == "PASS" for r in rows))


if __name__ == "__main__":
    unittest.main()
