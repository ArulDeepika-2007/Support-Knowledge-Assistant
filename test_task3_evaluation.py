"""Focused tests for grouped Task 3 evaluation."""
import unittest
from dataclasses import replace

from knowledge_base import ABSTAIN_ANSWER
from support_assistant import handle_kb_query
from task3_evaluate import (
    evaluate_held_out, group_breakdown, grouped_folds, load_inputs, response_category,
    score_response, summary, validation_cases,
)


class TestTask3Evaluation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_inputs()

    def test_normal_grounded_answer(self):
        record = next(r for r in self.records if r.expected_action == "answer")
        observed = handle_kb_query(record.question, records=self.records)
        scores = score_response(record, observed, self.records)
        self.assertTrue(scores["correct"])
        self.assertTrue(scores["cited_support"])

    def test_empty_input_abstains(self):
        for query in ("", None, "   "):
            result = handle_kb_query(query, records=self.records)
            self.assertEqual(result.action, "abstain")
            self.assertEqual(result.answer, ABSTAIN_ANSWER)
            self.assertIsNone(result.case_id)

    def test_constraint_violation_uses_supplied_unknown(self):
        record = next(r for r in self.records if r.expected_action == "abstain")
        result = handle_kb_query(record.question, records=self.records)
        self.assertEqual(result.action, "abstain")
        self.assertEqual(result.answer, record.reference_answer)

    def test_unsupported_question_abstains_without_references(self):
        result = handle_kb_query(self.records[0].question, records=[])
        self.assertEqual(result.action, "abstain")
        self.assertIsNone(result.case_id)

    def test_grouped_folds_exclude_all_duplicates(self):
        folds = list(grouped_folds(self.records))
        self.assertEqual(len(folds), len({r.question for r in self.records}))
        self.assertEqual(sum(len(h) for h, _ in folds), len(self.records))
        for held, reference in folds:
            self.assertTrue({r.case_id for r in held}.isdisjoint(r.case_id for r in reference))
            self.assertTrue({r.question for r in held}.isdisjoint(r.question for r in reference))

    def test_unsupported_answer_never_scores_correct(self):
        record = next(r for r in self.records if r.expected_action == "answer")
        observed = handle_kb_query(record.question, records=self.records)
        scores = score_response(record, observed, [])
        self.assertTrue(scores["action_correct"])
        self.assertTrue(scores["answer_exact"])
        self.assertFalse(scores["grounded"])
        self.assertFalse(scores["correct"])

    def test_wrong_citation_never_scores_correct(self):
        record = next(r for r in self.records if r.expected_action == "answer")
        observed = handle_kb_query(record.question, records=self.records)
        altered = replace(observed, case_id=None, matching_case_ids=())
        self.assertFalse(score_response(record, altered, self.records)["correct"])

    def test_reporting_separates_abstentions_and_supported_answers(self):
        held_out = evaluate_held_out(self.records)
        metrics = summary(held_out)
        self.assertEqual(metrics["safe_abstentions"] + metrics["evidence_supported_answers"]
                         + metrics["unsupported_responses"], len(held_out))
        self.assertEqual(metrics["evidence_supported_answers"], 0)
        record = next(r for r in self.records if r.expected_action == "answer")
        observed = handle_kb_query(record.question, records=self.records)
        row = {"observed": {"action": observed.action},
               "scores": score_response(record, observed, self.records)}
        self.assertEqual(response_category(row), "evidence_supported_answers")
        row["scores"] = score_response(record, observed, [])
        self.assertEqual(response_category(row), "unsupported_responses")

    def test_question_group_reporting(self):
        held_out = evaluate_held_out(self.records)
        groups = group_breakdown(held_out)
        self.assertEqual(len(groups), len({r.question for r in self.records}))
        self.assertEqual(sum(g["records"] for g in groups), len(held_out))
        self.assertEqual(sum(g["expected_action_matches"] for g in groups),
                         sum(r["scores"]["action_correct"] for r in held_out))
        self.assertEqual(sum(g["failures"] for g in groups),
                         sum(not r["scores"]["correct"] for r in held_out))
        self.assertEqual(sum(g["abstentions"] for g in groups),
                         sum(r["scores"]["assistant_abstained"] for r in held_out))

    def test_template_and_repeatable_results(self):
        cases = validation_cases(self.records)
        self.assertEqual([r["test_id"] for r in cases], ["T01", "T02", "T03"])
        self.assertTrue(all(r["pass_fail"] == "PASS" for r in cases))
        first = evaluate_held_out(self.records)
        self.assertEqual(len(first), len(self.records))
        self.assertEqual(first, evaluate_held_out(self.records))


if __name__ == "__main__":
    unittest.main()
