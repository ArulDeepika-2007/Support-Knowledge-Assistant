# Final Validation Report

## 1. Project Name
**Support Knowledge Assistant (Simulated)**

---

## 2. Six Supported Intents
The assistant classifies user queries into six predefined customer support intents (plus an `Unknown Intent` fallback for unmatched or empty queries):

1. **Password Reset** — Forgotten passwords, reset links, changing or creating a new password.
2. **Order Tracking** — Order status checks, tracking numbers, shipping and delivery progress.
3. **Refund Request** — Return requests, damaged or defective items, reimbursements, order cancellations.
4. **Account Access** — Locked accounts, sign-in/login failures, two-factor authentication (2FA), account recovery.
5. **Payment Issue** — Declined cards, double/duplicate charges, invoice and checkout payment failures.
6. **Contact Support** — Requests to speak with a human agent, customer service email, phone, or live chat.

*(Fallback: **Unknown Intent** when no predefined keywords match.)*

---

## 3. Validation Summary
- **Total test cases:** 10
- **Test results:** 10 passed, 0 failed
- **Accuracy:** 100% (100.0%)

### Per-Case Test Results (`test_cases.csv`)

| Test ID | Simulated User Query | Expected Intent | Predicted Intent | Status |
| :--- | :--- | :--- | :--- | :--- |
| T01 | I forgot my password and need to reset it. | Password Reset | Password Reset | PASS |
| T02 | Where is my order? Can I get a tracking number? | Order Tracking | Order Tracking | PASS |
| T03 | My item arrived damaged and I want a refund. | Refund Request | Refund Request | PASS |
| T04 | My account is locked and I cannot sign in. | Account Access | Account Access | PASS |
| T05 | My credit card was declined at checkout. | Payment Issue | Payment Issue | PASS |
| T06 | How can I talk to a human support agent? | Contact Support | Contact Support | PASS |
| T07 | My password reset link expired, please send another. | Password Reset | Password Reset | PASS |
| T08 | Has my package shipped yet? When will it arrive? | Order Tracking | Order Tracking | PASS |
| T09 | I saw a double charge on my latest invoice. | Payment Issue | Payment Issue | PASS |
| T10 | What are your holiday store hours in December? | Unknown Intent | Unknown Intent | PASS |

---

## 4. Testing Method
Validation was executed using `run_tests.py` against the 10 simulated test queries stored in `test_cases.csv`:

1. `run_tests.py` reads each row (`test_id`, `query`, `expected_intent`) from `test_cases.csv` via Python's built-in `csv.DictReader`.
2. For each query, it calls `handle_query(query)` from `support_assistant.py` to obtain `(predicted_intent, response)`.
3. Each test case is marked `PASS` only if:
   - `predicted_intent == expected_intent`,
   - a non-empty predefined response is returned, and
   - the response includes the expected intent header tag (`[Expected Intent]`, or `Unknown Intent` fallback).
4. The script reports per-case results, total passed/failed counts, overall accuracy percentage, and exits with status code `0` when all cases pass.

Executed command:
```bash
python run_tests.py
```
Observed exit code: `0` (`Summary: 10/10 test cases passed (100.0% accuracy)`).

---

## 5. Assumptions
- **English-language input:** Queries are assumed to be written in standard English without heavy slang or severe misspellings.
- **Single primary intent per query:** Each customer query is assumed to express one primary support topic at a time.
- **Offline simulated environment:** All responses use original simulated data for the fictional store *Northstar Goods* (`*.northstargoods.example`, order `#NS-10482`) with no external API calls or real customer database connections.
- **Standard library runtime:** Target users can run the application and test suite using standard Python (3.9+) with zero third-party dependencies.

---

## 6. Design Decisions
- **Weighted keyword and phrase scoring (`score_intent`):** Instead of stopping at the first matched word, every intent is scored across all its keywords. Multi-word phrases (such as `"forgot my password"`, `"credit card"`, and `"double charge"`) score `2` points, while single keywords score `1` point.
- **Word-boundary regex matching (`\b...\b`):** Whole-word and exact-phrase boundaries prevent false-positive substring matches (for example, `"pay"` matching inside `"display"`).
- **Text normalization (`normalize_text`):** Queries are lowercased, stripped of punctuation (preserving hyphens such as `two-factor`), and normalized to single spaces prior to matching.
- **Deterministic tie-breaking (`INTENT_PRIORITY`):** Equal scores resolve deterministically in priority order (`Password Reset`, `Refund Request`, `Order Tracking`, `Payment Issue`, `Account Access`, `Contact Support`) so specific actionable intents take precedence over general support phrasing.
- **Centralized knowledge base (`INTENT_DATA`):** Intents, keywords, and predefined responses live in a single Python dictionary for beginner readability and easy maintenance.

---

## 7. Limitations
- **Exact normalized keyword dependency:** Typos (e.g., `"pasword"`) or unlisted synonyms (e.g., `"parcel"` instead of `"package"`) will not match unless added to `INTENT_DATA`.
- **No semantic or negation awareness:** Rule-based keyword matching does not parse negation (e.g., `"I do not need a refund, just tracking"`) or multi-turn conversation context.
- **Single-intent output:** Queries combining multiple requests in one sentence return only the highest-scoring intent.
- **Static simulated responses:** Without external integrations or a live database, the assistant cannot verify real user accounts, look up live order statuses, or process refunds.

---

## 8. Conclusion
The **Support Knowledge Assistant (Simulated)** meets all project requirements using beginner-friendly, well-commented Python code and original simulated data without external dependencies. Automated validation against `test_cases.csv` confirmed **10 passed, 0 failed, and 100% accuracy** across all six supported intents and the `Unknown Intent` fallback, demonstrating that the application is verified and ready for demonstration.
