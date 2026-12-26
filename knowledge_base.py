"""
Knowledge Base Retrieval & Grounded Answering (Task 2)
====================================================
Loads the SWYNEX synthetic knowledge base from 'data/practice-data.csv'
using only the Python Standard Library, retrieves matching reference records
above a justified similarity threshold, and returns answers strictly constrained
to the matched 'reference_answer' field while respecting 'expected_action'.

Note: All records in 'data/practice-data.csv' are fictional practice values.
This module never invents answers or falls back to Task 1 static responses.
"""

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


# Required schema columns defined by data/data-dictionary (1).csv
REQUIRED_COLUMNS = (
    "case_id",
    "intent",
    "question",
    "reference_answer",
    "expected_action",
)

# Valid action labels defined in data/practice-data.csv
VALID_ACTIONS = frozenset({"answer", "route to support", "abstain"})

# Standard fallback answer when verified evidence is unavailable or restricted
ABSTAIN_ANSWER = "No verified answer is available."

# Justified minimum content-token similarity threshold (0.0 to 1.0).
# A threshold of 0.50 requires at least 50% overlap of meaningful non-stopword
# tokens on the question (or combined question+intent) so generic words or
# unrelated queries do not trigger false-positive matches.
DEFAULT_MIN_SCORE = 0.50

# Default knowledge base CSV location relative to this module
DEFAULT_KB_PATH = Path(__file__).resolve().parent / "data" / "practice-data.csv"

# Common English function/question words excluded during content-token scoring
# so shared phrasing like "how do i" or "can you" does not inflate unrelated matches.
STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "be",
        "can",
        "do",
        "for",
        "how",
        "i",
        "in",
        "is",
        "it",
        "me",
        "my",
        "of",
        "on",
        "or",
        "please",
        "the",
        "to",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "with",
        "you",
        "your",
    }
)


@dataclass(frozen=True)
class KnowledgeRecord:
    """Represents a single synthetic knowledge base row from practice-data.csv."""

    case_id: str
    intent: str
    question: str
    reference_answer: str
    expected_action: str


@dataclass(frozen=True)
class RetrievalMatch:
    """Represents a scored knowledge base match with tied case IDs for provenance."""

    record: KnowledgeRecord
    score: float
    matching_case_ids: tuple[str, ...]


@dataclass(frozen=True)
class GroundedResponse:
    """Structured evidence-grounded response returned by the knowledge base."""

    query: str
    action: str
    answer: str
    score: float
    case_id: Optional[str]
    matching_case_ids: tuple[str, ...]
    intent: Optional[str]
    matched_question: Optional[str]
    reference_answer: Optional[str]
    expected_action: Optional[str]
    reason: str


def normalize_text(text: object) -> str:
    """
    Normalize input text for consistent matching:
    - Non-strings become empty strings
    - Lowercased and stripped
    - Punctuation (except hyphens) replaced by spaces
    - Repeated whitespace collapsed to single spaces
    """
    if not isinstance(text, str):
        return ""
    lowered = text.lower().strip()
    cleaned = re.sub(r"[^\w\s-]", " ", lowered)
    return re.sub(r"\s+", " ", cleaned).strip()


def extract_content_tokens(text: object) -> frozenset[str]:
    """
    Extract normalized non-stopword tokens from text for lexical similarity scoring.
    """
    normalized = normalize_text(text)
    if not normalized:
        return frozenset()
    tokens = [tok for tok in normalized.split() if tok not in STOPWORDS]
    return frozenset(tokens)


def validate_columns(fieldnames: Optional[list[str]]) -> None:
    """
    Validate that all required schema columns exist in the CSV header.
    Raises ValueError if the header is missing or incomplete.
    """
    if not fieldnames:
        raise ValueError("Knowledge base CSV is missing a header row.")

    cleaned_fields = {name.strip() for name in fieldnames if isinstance(name, str)}
    missing = [col for col in REQUIRED_COLUMNS if col not in cleaned_fields]
    if missing:
        raise ValueError(
            f"Knowledge base CSV is missing required columns: {', '.join(missing)}"
        )


def load_knowledge_base(csv_path: Path = DEFAULT_KB_PATH) -> list[KnowledgeRecord]:
    """
    Load reference records from 'data/practice-data.csv'.
    Preserves 'case_id' strictly as text and validates required columns and actions.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Knowledge base file not found: {path}")

    records: list[KnowledgeRecord] = []
    with path.open(mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        validate_columns(reader.fieldnames)

        for row_num, row in enumerate(reader, start=2):
            # Preserve case_id explicitly as a string
            case_id = str(row["case_id"]).strip()
            intent = str(row["intent"]).strip()
            question = str(row["question"]).strip()
            reference_answer = str(row["reference_answer"]).strip()
            expected_action = str(row["expected_action"]).strip()

            if not case_id:
                raise ValueError(f"Row {row_num}: 'case_id' cannot be empty.")
            if expected_action not in VALID_ACTIONS:
                raise ValueError(
                    f"Row {row_num} ({case_id}): unexpected action '{expected_action}'."
                )

            records.append(
                KnowledgeRecord(
                    case_id=case_id,
                    intent=intent,
                    question=question,
                    reference_answer=reference_answer,
                    expected_action=expected_action,
                )
            )

    if not records:
        raise ValueError(f"Knowledge base file contains no records: {path}")

    return records


def _jaccard_similarity(tokens_a: frozenset[str], tokens_b: frozenset[str]) -> float:
    """Compute Jaccard similarity in [0.0, 1.0] between two token sets."""
    if not tokens_a or not tokens_b:
        return 0.0
    union = tokens_a | tokens_b
    return len(tokens_a & tokens_b) / len(union)


def score_record(query: str, record: KnowledgeRecord) -> float:
    """
    Score how closely a query matches a knowledge base record.

    - Exact normalized match with record.question scores 1.0.
    - Otherwise uses the maximum of:
      * Jaccard similarity on question content tokens
      * Jaccard similarity on intent content tokens (weighted 0.85 so single
        generic intent words alone do not cross the 0.50 threshold)
      * Jaccard similarity on combined question + intent content tokens
    """
    norm_query = normalize_text(query)
    if not norm_query:
        return 0.0

    norm_question = normalize_text(record.question)
    if norm_query == norm_question:
        return 1.0

    query_tokens = extract_content_tokens(norm_query)
    if not query_tokens:
        return 0.0

    question_tokens = extract_content_tokens(record.question)
    intent_tokens = extract_content_tokens(record.intent)
    combined_tokens = question_tokens | intent_tokens

    q_score = _jaccard_similarity(query_tokens, question_tokens)
    i_score = _jaccard_similarity(query_tokens, intent_tokens) * 0.85
    all_score = _jaccard_similarity(query_tokens, combined_tokens)

    return round(max(q_score, i_score, all_score), 4)


def retrieve_best_match(
    query: str,
    records: list[KnowledgeRecord],
    min_score: float = DEFAULT_MIN_SCORE,
) -> tuple[Optional[RetrievalMatch], float]:
    """
    Retrieve the highest-scoring knowledge base match meeting 'min_score'.

    Returns (RetrievalMatch | None, best_observed_score).
    Duplicate records with identical content and top score are grouped in
    'matching_case_ids' while selecting the first matching record deterministically.
    """
    if not normalize_text(query) or not records:
        return None, 0.0

    scored: list[tuple[KnowledgeRecord, float]] = [
        (rec, score_record(query, rec)) for rec in records
    ]
    best_score = max(score for _, score in scored)

    if best_score < min_score:
        return None, best_score

    top_records = [rec for rec, score in scored if score == best_score]
    primary = top_records[0]

    # Collect all case_ids for records sharing the exact same best match content
    tied_case_ids = tuple(
        rec.case_id
        for rec in top_records
        if (
            rec.intent == primary.intent
            and rec.question == primary.question
            and rec.reference_answer == primary.reference_answer
            and rec.expected_action == primary.expected_action
        )
    )

    return (
        RetrievalMatch(
            record=primary,
            score=best_score,
            matching_case_ids=tied_case_ids,
        ),
        best_score,
    )


def answer_query(
    query: object,
    records: Optional[list[KnowledgeRecord]] = None,
    min_score: float = DEFAULT_MIN_SCORE,
) -> GroundedResponse:
    """
    Retrieve relevant evidence from the knowledge base and generate a strictly
    grounded response, or abstain when evidence is unavailable or restricted.
    """
    raw_query = query if isinstance(query, str) else ""
    if not normalize_text(raw_query):
        return GroundedResponse(
            query=raw_query,
            action="abstain",
            answer=ABSTAIN_ANSWER,
            score=0.0,
            case_id=None,
            matching_case_ids=(),
            intent=None,
            matched_question=None,
            reference_answer=None,
            expected_action=None,
            reason="Empty or missing query.",
        )

    kb_records = records if records is not None else load_knowledge_base()
    match, best_score = retrieve_best_match(raw_query, kb_records, min_score=min_score)

    if match is None:
        return GroundedResponse(
            query=raw_query,
            action="abstain",
            answer=ABSTAIN_ANSWER,
            score=best_score,
            case_id=None,
            matching_case_ids=(),
            intent=None,
            matched_question=None,
            reference_answer=None,
            expected_action=None,
            reason=(
                f"No knowledge base record met the minimum matching threshold "
                f"({min_score:.2f}); best score was {best_score:.4f}."
            ),
        )

    rec = match.record
    if rec.expected_action == "abstain":
        # Respect restricted / unknown-request records by abstaining cleanly
        grounded_answer = rec.reference_answer or ABSTAIN_ANSWER
        return GroundedResponse(
            query=raw_query,
            action="abstain",
            answer=grounded_answer,
            score=match.score,
            case_id=rec.case_id,
            matching_case_ids=match.matching_case_ids,
            intent=rec.intent,
            matched_question=rec.question,
            reference_answer=rec.reference_answer,
            expected_action=rec.expected_action,
            reason="Matched knowledge base record specifies abstain.",
        )

    return GroundedResponse(
        query=raw_query,
        action=rec.expected_action,
        answer=rec.reference_answer,
        score=match.score,
        case_id=rec.case_id,
        matching_case_ids=match.matching_case_ids,
        intent=rec.intent,
        matched_question=rec.question,
        reference_answer=rec.reference_answer,
        expected_action=rec.expected_action,
        reason="Grounded strictly in matched knowledge base reference_answer.",
    )
