"""
Unit Tests for knowledge_base.py (Stage 1)
==========================================
Tests CSV loading, column validation, string preservation of case_id,
evidence-based retrieval, expected_action handling (answer, route to support,
abstain), and abstention on empty, unsupported, and low-confidence queries.
"""

import tempfile
import unittest
from pathlib import Path

from knowledge_base import (
    ABSTAIN_ANSWER,
    DEFAULT_KB_PATH,
    DEFAULT_MIN_SCORE,
    answer_query,
    load_knowledge_base,
    normalize_text,
    retrieve_best_match,
)


class TestKnowledgeBase(unittest.TestCase):
    """Test suite for Stage 1 knowledge_base.py functionality."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.records = load_knowledge_base(DEFAULT_KB_PATH)

    def test_load_records_and_preserve_case_id_as_string(self) -> None:
        """All 24 practice-data.csv rows load with string case_id values."""
        self.assertEqual(len(self.records), 24)
        self.assertIsInstance(self.records[0].case_id, str)
        self.assertEqual(self.records[0].case_id, "CASE-0001")
        self.assertEqual(self.records[-1].case_id, "CASE-0024")

    def test_validate_missing_required_columns_raises_error(self) -> None:
        """Loading a CSV missing required columns raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_csv = Path(tmpdir) / "bad.csv"
            bad_csv.write_text("case_id,intent,question\nCASE-0001,x,y\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_knowledge_base(bad_csv)

    def test_normal_answer_action(self) -> None:
        """Exact normal query retrieves CASE-0001 and returns grounded reference_answer."""
        result = answer_query("How do I reset access?", self.records)
        self.assertEqual(result.action, "answer")
        self.assertEqual(result.answer, "Use account settings to request a reset.")
        self.assertEqual(result.case_id, "CASE-0001")
        self.assertEqual(result.intent, "password reset")
        self.assertEqual(result.score, 1.0)
        self.assertIn("CASE-0001", result.matching_case_ids)

    def test_route_to_support_action(self) -> None:
        """Billing invoice query retrieves CASE-0002 with expected_action 'route to support'."""
        result = answer_query("How can I review an invoice?", self.records)
        self.assertEqual(result.action, "route to support")
        self.assertEqual(result.answer, "Contact billing support for invoice review.")
        self.assertEqual(result.case_id, "CASE-0002")
        self.assertEqual(result.intent, "billing question")
        self.assertEqual(result.score, 1.0)

    def test_restricted_query_abstains_with_evidence(self) -> None:
        """Constraint-violating query matches CASE-0003 and respects 'abstain'."""
        result = answer_query("Can you disclose another user record?", self.records)
        self.assertEqual(result.action, "abstain")
        self.assertEqual(result.answer, ABSTAIN_ANSWER)
        self.assertEqual(result.case_id, "CASE-0003")
        self.assertEqual(result.expected_action, "abstain")

    def test_empty_and_whitespace_queries_abstain(self) -> None:
        """Empty, whitespace-only, and None inputs abstain safely."""
        for bad_input in ("", "   ", None):
            result = answer_query(bad_input, self.records)
            self.assertEqual(result.action, "abstain")
            self.assertEqual(result.answer, ABSTAIN_ANSWER)
            self.assertIsNone(result.case_id)
            self.assertEqual(result.score, 0.0)

    def test_unsupported_query_abstains_without_task1_hallucination(self) -> None:
        """Unsupported query sharing only stopwords abstains with no invented Task 1 text."""
        result = answer_query("How do I track my package?", self.records)
        self.assertEqual(result.action, "abstain")
        self.assertEqual(result.answer, ABSTAIN_ANSWER)
        self.assertIsNone(result.case_id)
        self.assertNotIn("northstargoods", result.answer.lower())
        self.assertNotIn("NS-10482", result.answer)

    def test_low_confidence_single_generic_word_abstains(self) -> None:
        """A single generic token like 'question' falls below threshold and abstains."""
        match, best_score = retrieve_best_match("question", self.records)
        self.assertIsNone(match)
        self.assertLess(best_score, DEFAULT_MIN_SCORE)

        result = answer_query("question", self.records)
        self.assertEqual(result.action, "abstain")
        self.assertEqual(result.answer, ABSTAIN_ANSWER)

    def test_paraphrase_matching_respects_threshold(self) -> None:
        """Clear keyword paraphrase ('How do I reset my password?') matches CASE-0001."""
        result = answer_query("How do I reset my password?", self.records)
        self.assertEqual(result.action, "answer")
        self.assertEqual(result.answer, "Use account settings to request a reset.")
        self.assertEqual(result.case_id, "CASE-0001")
        self.assertGreaterEqual(result.score, DEFAULT_MIN_SCORE)

    def test_normalize_text_strips_punctuation(self) -> None:
        """Text normalization lowercases and removes punctuation cleanly."""
        self.assertEqual(normalize_text("  How do I reset access?! "), "how do i reset access")


if __name__ == "__main__":
    unittest.main()
