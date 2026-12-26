"""
Support Knowledge Assistant (Simulated)
=======================================
A beginner-friendly, keyword-based customer support assistant that classifies
user queries into six predefined support intents (plus an Unknown Intent
fallback) and displays simulated predefined responses.

Note: All company names, order numbers, contact details, and responses in
this file are completely original and simulated. This application does not
connect to any external APIs or real customer databases.
"""

import re
import sys
from pathlib import Path
from typing import Optional

from knowledge_base import (
    ABSTAIN_ANSWER,
    DEFAULT_KB_PATH,
    DEFAULT_MIN_SCORE,
    GroundedResponse,
    KnowledgeRecord,
    answer_query,
    load_knowledge_base,
)


# ---------------------------------------------------------------------------
# Simulated Knowledge Base: Intents, Keywords, and Predefined Responses
# ---------------------------------------------------------------------------

# Each intent maps to:
#   - "keywords": words or short phrases commonly used for that intent
#   - "response": a helpful, simulated predefined answer for the user
INTENT_DATA = {
    "Password Reset": {
        "keywords": [
            "password",
            "forgot password",
            "reset password",
            "change password",
            "new password",
            "reset link",
            "forgot my password",
            "passcode",
        ],
        "response": (
            "[Password Reset]\n"
            "You can reset your password by visiting our simulated Help Portal:\n"
            "  1. Go to https://account.northstargoods.example/reset\n"
            "  2. Enter your registered email address and select 'Send Reset Link'.\n"
            "  3. Open the simulated verification email (valid for 15 minutes) "
            "and choose a new password.\n"
            "Tip: If you do not see the email, check your spam or junk folder."
        ),
    },
    "Order Tracking": {
        "keywords": [
            "track",
            "tracking",
            "tracking number",
            "where is my order",
            "order status",
            "delivery",
            "package",
            "shipped",
            "shipping",
            "shipment",
            "arrive",
        ],
        "response": (
            "[Order Tracking]\n"
            "To check the status of your simulated order (e.g., Order #NS-10482):\n"
            "  1. Visit https://orders.northstargoods.example/track\n"
            "  2. Enter your simulated order ID and billing ZIP/postal code.\n"
            "  3. View your current shipping stage (Processing, Shipped, or Delivered).\n"
            "Standard simulated delivery takes 3 to 5 business days after dispatch."
        ),
    },
    "Refund Request": {
        "keywords": [
            "refund",
            "money back",
            "return",
            "returned",
            "damaged",
            "defective",
            "reimbursement",
            "cancel order",
            "request a refund",
        ],
        "response": (
            "[Refund Request]\n"
            "We are happy to help with your simulated refund request:\n"
            "  1. Eligible items can be returned within 30 days of delivery.\n"
            "  2. Submit a return request at https://returns.northstargoods.example\n"
            "  3. Once the simulated return is approved, refunds are processed "
            "back to the original payment method within 5 to 7 business days."
        ),
    },
    "Account Access": {
        "keywords": [
            "account",
            "locked",
            "account locked",
            "cannot log in",
            "cant log in",
            "can't log in",
            "cannot sign in",
            "cant sign in",
            "can't sign in",
            "login",
            "sign in",
            "two-factor",
            "2fa",
            "verification code",
            "suspended",
            "unlock",
        ],
        "response": (
            "[Account Access]\n"
            "If you cannot access your simulated Northstar Goods account:\n"
            "  1. Confirm you are using the email address linked to your profile.\n"
            "  2. Wait 15 minutes if your account was temporarily locked after "
            "multiple failed login attempts.\n"
            "  3. For two-factor authentication (2FA) issues, use a backup code "
            "at https://account.northstargoods.example/recovery."
        ),
    },
    "Payment Issue": {
        "keywords": [
            "payment",
            "credit card",
            "debit card",
            "card declined",
            "declined",
            "billing",
            "charged twice",
            "double charge",
            "charge",
            "invoice",
            "transaction",
            "checkout failed",
            "failed payment",
        ],
        "response": (
            "[Payment Issue]\n"
            "To resolve a simulated billing or payment problem:\n"
            "  1. Verify your card number, expiration date, CVV, and billing address.\n"
            "  2. Ensure your bank has not placed a temporary hold on online purchases.\n"
            "  3. If you see a duplicate pending charge, it usually clears within "
            "2 to 3 business days. You can also try another payment method at checkout."
        ),
    },
    "Contact Support": {
        "keywords": [
            "contact",
            "support",
            "human",
            "agent",
            "representative",
            "customer service",
            "speak to someone",
            "talk to",
            "phone",
            "email",
            "help desk",
            "live chat",
        ],
        "response": (
            "[Contact Support]\n"
            "You can reach our simulated Northstar Goods support team through "
            "these channels:\n"
            "  - Simulated Email: support@northstargoods.example\n"
            "  - Simulated Phone: +1 (555) 014-8920 (Mon-Fri, 9:00 AM - 6:00 PM)\n"
            "  - Simulated Live Chat: https://help.northstargoods.example/chat"
        ),
    },
}

# Fallback label and response when no predefined intent matches the query
UNKNOWN_INTENT = "Unknown Intent"

UNKNOWN_RESPONSE = (
    "[Unknown Intent]\n"
    "Sorry, I could not match your question to one of my supported topics.\n"
    "I can help with: Password Reset, Order Tracking, Refund Request, "
    "Account Access, Payment Issue, and Contact Support.\n"
    "Please rephrase your question or ask to contact support for further help."
)

# Tie-breaker priority order if two intents receive the exact same keyword score.
# Specific intents are placed ahead of broader ones (like Contact Support).
INTENT_PRIORITY = [
    "Password Reset",
    "Refund Request",
    "Order Tracking",
    "Payment Issue",
    "Account Access",
    "Contact Support",
]


def normalize_text(text: str) -> str:
    """
    Clean and normalize user input for consistent keyword matching.

    - Converts text to lowercase
    - Collapses multiple spaces into a single space
    - Strips leading and trailing whitespace
    """
    if not isinstance(text, str):
        return ""
    lowered = text.lower().strip()
    # Replace punctuation (except hyphens inside words like two-factor) with spaces
    cleaned = re.sub(r"[^\w\s-]", " ", lowered)
    # Collapse repeated whitespace into a single space
    return re.sub(r"\s+", " ", cleaned).strip()


def score_intent(normalized_query: str, keywords: list[str]) -> int:
    """
    Calculate a match score for a single intent based on how many of its
    keywords or phrases appear in the normalized query.

    Multi-word phrases receive a weight of 2 because they are more specific
    than single words (weight of 1). Word boundaries (\\b) are used so that
    partial word matches (e.g., 'pay' inside 'display') are avoided.
    """
    score = 0
    for keyword in keywords:
        normalized_keyword = normalize_text(keyword)
        if not normalized_keyword:
            continue

        # Match whole words or exact phrases using word boundaries
        pattern = r"\b" + re.escape(normalized_keyword) + r"\b"
        if re.search(pattern, normalized_query):
            # Multi-word phrases are stronger signals than single keywords
            word_count = len(normalized_keyword.split())
            score += 2 if word_count > 1 else 1

    return score


def classify_intent(query: str) -> str:
    """
    Classify a user query into one of the six predefined intents, or return
    'Unknown Intent' if no keywords match.
    """
    normalized_query = normalize_text(query)
    if not normalized_query:
        return UNKNOWN_INTENT

    best_intent = UNKNOWN_INTENT
    best_score = 0

    # Evaluate intents in priority order so deterministic tie-breaking happens naturally
    for intent_name in INTENT_PRIORITY:
        keywords = INTENT_DATA[intent_name]["keywords"]
        current_score = score_intent(normalized_query, keywords)

        # Update best match only when current_score strictly beats best_score
        if current_score > best_score:
            best_score = current_score
            best_intent = intent_name

    return best_intent


def get_response(intent: str) -> str:
    """
    Return the predefined simulated response for a given intent name.
    Falls back to UNKNOWN_RESPONSE if the intent is not recognized.
    """
    if intent in INTENT_DATA:
        return INTENT_DATA[intent]["response"]
    return UNKNOWN_RESPONSE


def handle_query(query: str) -> tuple[str, str]:
    """
    Process a user query end-to-end and return (predicted_intent, response_text).
    """
    intent = classify_intent(query)
    response = get_response(intent)
    return intent, response


def run_interactive_cli() -> None:
    """
    Start a simple interactive command-line loop so a user can test queries.
    """
    print("=" * 60)
    print("Support Knowledge Assistant (Simulated)")
    print("Simulated Company: Northstar Goods")
    print("=" * 60)
    print("Ask a customer support question, or type 'quit' / 'exit' to stop.\n")

    while True:
        try:
            user_query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Support Knowledge Assistant. Goodbye!")
            break

        if user_query.lower() in {"quit", "exit", "q"}:
            print("Exiting Support Knowledge Assistant. Goodbye!")
            break

        intent, response = handle_query(user_query)
        print(f"\nDetected Intent: {intent}")
        print(response)
        print("-" * 60)


def handle_kb_query(
    query: object,
    kb_path: Path = DEFAULT_KB_PATH,
    records: Optional[list[KnowledgeRecord]] = None,
    min_score: float = DEFAULT_MIN_SCORE,
) -> GroundedResponse:
    """
    Task 2 entry point: retrieve evidence from the SWYNEX knowledge base and
    return a GroundedResponse strictly constrained to matched reference_answer
    values, or abstain cleanly on empty, unsupported, restricted, or unavailable KB states.
    """
    raw_query = query if isinstance(query, str) else ""
    try:
        kb_records = records if records is not None else load_knowledge_base(kb_path)
    except (FileNotFoundError, ValueError, OSError) as exc:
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
            reason=f"Knowledge base unavailable: {exc}",
        )

    return answer_query(raw_query, records=kb_records, min_score=min_score)


def format_kb_response(result: GroundedResponse) -> str:
    """Format a GroundedResponse for human-readable terminal display."""
    evidence_id = result.case_id if result.case_id else "None"
    lines = [
        f"Action: {result.action}",
        f"Answer: {result.answer}",
        f"Evidence Case ID: {evidence_id} (score={result.score:.4f})",
    ]
    if result.matched_question:
        lines.append(f"Matched Record Question: {result.matched_question}")
    if result.matching_case_ids:
        lines.append(f"Matching Case IDs: {', '.join(result.matching_case_ids)}")
    lines.append(f"Reason: {result.reason}")
    return "\n".join(lines)


def run_kb_interactive_cli(kb_path: Path = DEFAULT_KB_PATH) -> None:
    """
    Start an interactive command-line loop backed by the Task 2 knowledge base.
    """
    print("=" * 60)
    print("Support Knowledge Assistant (Task 2 - Knowledge Base Mode)")
    print("=" * 60)
    print("Ask a question grounded in the knowledge base, or type 'quit' / 'exit'.\n")

    try:
        kb_records = load_knowledge_base(kb_path)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error loading knowledge base: {exc}")
        return

    while True:
        try:
            user_query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Support Knowledge Assistant. Goodbye!")
            break

        if user_query.lower() in {"quit", "exit", "q"}:
            print("Exiting Support Knowledge Assistant. Goodbye!")
            break

        result = handle_kb_query(user_query, records=kb_records)
        print()
        print(format_kb_response(result))
        print("-" * 60)


if __name__ == "__main__":
    if "--kb" in sys.argv[1:]:
        run_kb_interactive_cli()
    else:
        run_interactive_cli()
