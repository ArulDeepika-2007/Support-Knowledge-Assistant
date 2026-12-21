# Support Knowledge Assistant (Simulated)

A beginner-friendly, Python-based customer support assistant that classifies user queries into six predefined support intents using keyword matching and displays simulated predefined responses. When no keywords match, it returns an **Unknown Intent** fallback response.

> **Disclaimer:** All company names (`Northstar Goods`), order IDs (`NS-10482`), URLs (`*.northstargoods.example`), email addresses, phone numbers, and test queries in this project are **original simulated sample data**. The application operates completely offline and does not connect to any external services, APIs, or real customer databases.

---

## Supported Intents

1. **Password Reset** — Forgotten passwords, reset links, changing or updating a password.
2. **Order Tracking** — Package delivery status, tracking numbers, shipping progress.
3. **Refund Request** — Returns, damaged/defective items, reimbursements, order cancellations.
4. **Account Access** — Locked accounts, sign-in trouble, two-factor authentication (2FA), suspended profiles.
5. **Payment Issue** — Declined cards, double/duplicate charges, checkout failures, billing invoices.
6. **Contact Support** — Speaking to a human agent, customer service phone/email/chat details.
7. **Unknown Intent (Fallback)** — Returned when a query is empty or matches none of the predefined keywords.

---

## Project Structure

- `support_assistant.py` — Core keyword classification logic, simulated knowledge base (`INTENT_DATA`), `Unknown Intent` fallback, and interactive command-line interface (CLI).
- `test_cases.csv` — CSV file containing 10 original simulated test queries (`test_id`, `query`, `expected_intent`).
- `run_tests.py` — Automated validation script that executes `test_cases.csv` against `support_assistant.py` and prints a pass/fail summary.
- `README.md` — Project documentation including assumptions, design decisions, validation method, and limitations.

---

## How to Run

### Requirements
- Python 3.9+ (uses only the Python Standard Library: `re`, `csv`, `sys`, `pathlib` — no third-party packages required).

### 1. Run the Interactive Assistant
```bash
python support_assistant.py
```
Type any customer support question at the `You:` prompt, or type `quit` / `exit` to stop.

### 2. Run the Validation Suite
```bash
python run_tests.py
```
This reads `test_cases.csv`, classifies all 10 test cases, checks that the predicted intent and response match expectations, and reports overall accuracy.

---

## Project Documentation

### 1. Assumptions
- **English-language input:** User queries are assumed to be written in English without heavy slang or severe misspellings.
- **Single-intent queries:** Each user message is assumed to express one primary customer support need at a time.
- **Simulated environment:** All responses represent static guidance for a fictional store (*Northstar Goods*) rather than live account lookups, ticket creation, or payment processing.
- **Standard library only:** Target users and learners can run the project immediately with standard Python without installing external NLP or ML libraries.

### 2. Design Decisions
- **Keyword and phrase scoring over binary matching:** Instead of stopping at the first keyword found, `score_intent()` evaluates all six intents and accumulates points for every matching keyword/phrase. Single-word matches earn `1` point, while multi-word phrases (such as `"forgot my password"`, `"credit card"`, or `"double charge"`) earn `2` points because multi-word phrases carry stronger intent signal.
- **Word-boundary matching (`\b...\b`):** Using regular expression word boundaries prevents false-positive substring matches (for example, `"pay"` matching `"display"` or `"card"` matching `"discard"`).
- **Input normalization (`normalize_text`):** Queries are lowercased, stripped of punctuation (preserving hyphens for terms like `two-factor`), and normalized to single spaces before matching.
- **Deterministic tie-breaking (`INTENT_PRIORITY`):** If two intents achieve the exact same score, intents are evaluated in an explicit priority order (`Password Reset`, `Refund Request`, `Order Tracking`, `Payment Issue`, `Account Access`, `Contact Support`) so specific actionable intents take precedence over general `"Contact Support"` phrasing.
- **Data-driven knowledge base (`INTENT_DATA`):** Keywords and responses are stored in a centralized Python dictionary, making it easy for beginners to add new keywords, edit responses, or introduce new intents without rewriting classification logic.

### 3. Validation Method
- **Test dataset (`test_cases.csv`):** A separate CSV file holds 10 original simulated test cases spanning all six supported intents plus `Unknown Intent`.
- **Automated test runner (`run_tests.py`):**
  1. Loads every row from `test_cases.csv` using Python's `csv.DictReader`.
  2. Calls `handle_query(query)` to get `(predicted_intent, response)`.
  3. Verifies two conditions for each test case:
     - `predicted_intent == expected_intent`
     - A non-empty predefined response is returned (and includes the expected intent header).
  4. Prints per-case `[PASS]` / `[FAIL]` results, calculates total accuracy percentage, and returns exit code `0` if all 10 cases pass (or `1` on any failure).
- **Manual interactive verification:** Running `support_assistant.py` directly validates the interactive CLI loop, `Unknown Intent` handling, and clean exit (`quit`/`exit`).

### 4. Limitations
- **No typo or synonym tolerance:** Keyword matching requires exact normalized words or phrases. Misspellings (e.g., `"pasword"`) or unlisted synonyms (e.g., `"parcel"` instead of `"package"`) will not match unless explicitly added to `INTENT_DATA`.
- **No semantic or contextual understanding:** Keyword rules cannot understand negation (e.g., `"I do NOT want a refund, just tracking"`) or multi-turn conversation history.
- **Single-intent output:** If a user combines two distinct requests in one sentence (e.g., `"Reset my password and track my order"`), the classifier returns only the single highest-scoring intent.
- **Static simulated responses:** Because there is no backend database or external API integration, the assistant cannot check real order numbers, verify identity, or process actual refunds.
