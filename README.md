# Support Knowledge Assistant
### SWYNEX Internship Project – Define Support Intents and Test Cases

A beginner-friendly, Python-based customer support assistant developed across **Task 1 (Intent Classification)** and **Task 2 (Knowledge Base Integration)** using only the Python Standard Library.

- **Task 1** classifies user queries into six predefined support intents (plus `Unknown Intent`) using keyword/phrase scoring and displays simulated *Northstar Goods* guidance.
- **Task 2** integrates a local SWYNEX synthetic knowledge base (`data/practice-data.csv`) via `knowledge_base.py` and `handle_kb_query()` to retrieve matching reference records, constrain answers strictly to retrieved `reference_answer` evidence, cite matching `case_id` values, and explicitly abstain when verified evidence is unavailable or restricted.

## 1. Project Overview

The Support Knowledge Assistant is a Python-based simulated customer support application developed as part of the SWYNEX internship task.

The application identifies the intent behind a customer's question and provides a predefined response based on the detected category.

## 1. Synthetic Data & Privacy Notice

- All Task 1 entities (*Northstar Goods*, `NS-10482`, `*.northstargoods.example`, `support@northstargoods.example`, `+1 (555) 014-8920`) and all Task 2 SWYNEX dataset records (`CASE-0001` through `CASE-0024`) are **synthetic / fictional practice data**.
- This project runs completely offline using local files. It does **not** use `.env` secrets, passwords, API keys, external APIs, or real customer databases.

The project uses a simulated company named **Northstar Goods**. All sample questions, responses, and test data are synthetic and do not represent real customer information.

## 2. Project Objectives

- Identify common customer support intents.
- Classify customer questions into predefined categories.
- Provide relevant responses for recognized intents.
- Handle unrecognized questions using an Unknown Intent fallback.
- Validate the classification system using test cases.

## 2. Project Structure

```text
Week1_Portfolio/
├── data/
│   ├── data-dictionary (1).csv   # SWYNEX schema guide (5 fields)
│   ├── mock-input.json           # JSON mirror of the 24 synthetic cases
│   ├── practice-data.csv         # Primary Task 2 CSV knowledge base (24 rows)
│   └── validation-template.csv   # Task 2 validation template (T01-T03)
├── support_assistant.py          # Task 1 CLI/classifier + Task 2 handle_kb_query() entry point
├── knowledge_base.py             # Task 2 KB loader, retriever, and grounded responder
├── run_tests.py                  # Task 1 automated regression test runner
├── test_cases.csv                # Task 1 synthetic test queries (10 cases)
├── test_knowledge_base.py        # Task 2 unit test suite for knowledge_base.py (10 tests)
├── run_task2_validation.py       # Task 2 consistency, scenario, and error-handling validator
├── task2_validation_results.csv  # Generated Task 2 observed validation results
├── validation_report.md          # Task 1 validation report
└── README.md                     # Project documentation
```

## 3. Supported Intents

The application supports six main intents:

| Intent ID | Intent Name |
|---|---|
| INT-01 | Password Reset |
| INT-02 | Order Tracking |
| INT-03 | Refund Request |
| INT-04 | Account Access |
| INT-05 | Payment Issue |
| INT-06 | Contact Support |

An additional **Unknown Intent** category handles questions that do not match the supported intents.

Refer to `intent_matrix.md` for example questions, expected responses, and abstention conditions.

## 4. Technologies Used

- **Programming Language:** Python
- **Libraries:** Python Standard Library (`re`, CSV handling)
- **Testing:** Python-based automated test script
- **Data Format:** CSV
- **Development Environment:** Python-compatible IDE / terminal

## 5. Project Files

| File Name | Description |
|---|---|
| `support_assistant.py` | Main application for intent classification and responses |
| `run_tests.py` | Automated test execution script |
| `test_cases.csv` | Synthetic test inputs and expected intents |
| `intent_matrix.md` | Documentation of supported intents |
| `validation_report.md` | Project validation summary |
| `validation_evidence.md` | Expected and observed test results |
| `README.md` | Project documentation |

## 6. Setup and Execution

### Prerequisites

- Python 3 installed on the system.
- A terminal or command prompt.

### Run the Application

Open the project folder in a terminal and execute:

```bash
python support_assistant.py
```

Enter a customer support question when the application displays the input prompt.

Type `quit` or `exit` to close the application.

### Run Automated Tests

Execute:

```bash
python run_tests.py
```

The script checks the predicted intent against the expected intent in the synthetic test dataset.

## 3. Task 1 Functionality & Existing Test Results

### Supported Intents (`support_assistant.py`)
Task 1 classifies queries using `normalize_text()`, `score_intent()`, `classify_intent()`, `get_response()`, and `handle_query()` across six intents (plus `Unknown Intent`):
1. **Password Reset**
2. **Order Tracking**
3. **Refund Request**
4. **Account Access**
5. **Payment Issue**
6. **Contact Support**
7. **Unknown Intent** (fallback when no keywords match)

### Task 1 Regression Test Results
Executed via `python run_tests.py` against `test_cases.csv` (`T01`–`T10`):
- **Total test cases:** 10
- **Passed / Failed:** 10 passed, 0 failed
- **Accuracy:** `100.0%` (exit code `0`)

---

## 4. Task 2 Architecture & SWYNEX Data Files

### SWYNEX Data Files (`data/`)
| File | Format | Purpose |
| :--- | :--- | :--- |
| `data/data-dictionary (1).csv` | CSV | Defines the 5 required fields (`case_id`, `intent`, `question`, `reference_answer`, `expected_action`) and specifies preserving `case_id` as text and treating values as fictional practice data. |
| `data/practice-data.csv` | CSV | Primary knowledge base containing 24 synthetic rows (`CASE-0001`–`CASE-0024`) covering `password reset`, `billing question`, and `unknown request`. |
| `data/mock-input.json` | JSON | JSON array of the same 24 synthetic cases (`CASE-0001`–`CASE-0024`), used by `run_task2_validation.py` to verify CSV/JSON data consistency. |
| `data/validation-template.csv` | CSV | Defines the 3 required Task 2 validation scenarios (`T01` Normal input, `T02` Missing or empty input, `T03` Constraint violation) and output columns (`test_id,test_case,expected,observed,pass_fail,evidence`). |

### Task 2 Modules & Integration
- **`knowledge_base.py`**:
  - Loads `data/practice-data.csv` with `load_knowledge_base()`, validates all 5 required columns (`validate_columns()`) and `expected_action` values, and preserves `case_id` strictly as a string.
  - Retrieves matching records and returns a `GroundedResponse` containing `action`, `answer`, `score`, `case_id`, `matching_case_ids`, `intent`, `matched_question`, `reference_answer`, `expected_action`, and `reason`.
- **`support_assistant.py`**:
  - Preserves all Task 1 constants and functions unchanged.
  - Adds `handle_kb_query()`, `format_kb_response()`, and `run_kb_interactive_cli()` (`--kb` flag) as a separate Task 2 entry point, returning a safe `abstain` `GroundedResponse` if the KB file is missing or invalid (`FileNotFoundError`, `ValueError`, `OSError`).

---

## 5. How Evidence-Based Retrieval Works

1. **Input Guard & Normalization (`normalize_text`):**
   - Empty, whitespace-only, or non-string queries are rejected immediately before retrieval and routed to `abstain`.
   - Valid queries are lowercased, stripped of punctuation (preserving hyphens), and collapsed to single spaces.
2. **Stopword Filtering (`extract_content_tokens`):**
   - Common function/question words (`STOPWORDS`, such as `how`, `do`, `i`, `can`, `you`, `the`) are removed so generic phrasing does not create false-positive overlaps.
3. **Similarity Scoring (`score_record`):**
   - An exact normalized match against `record.question` scores `1.0`.
   - Otherwise, the score is the maximum of:
     - Jaccard similarity on `question` content tokens,
     - Jaccard similarity on `intent` content tokens weighted by `0.85`, and
     - Jaccard similarity on combined `question | intent` content tokens.
4. **Threshold & Provenance (`retrieve_best_match`):**
   - A minimum similarity threshold of `DEFAULT_MIN_SCORE = 0.50` is enforced.
   - If no record meets `0.50`, retrieval returns `None` and the assistant abstains.
   - When records tie at the top score (because `practice-data.csv` repeats 3 base cases across 24 rows), the first matching `case_id` is selected deterministically and all identical tied IDs are preserved in `matching_case_ids`.

---

## 6. Supported Actions (`answer`, `route to support`, `abstain`)

`answer_query()` strictly enforces the matched record's `expected_action` and never invents text or uses Task 1 hardcoded *Northstar Goods* responses:

- **`answer`** (e.g., `CASE-0001`, `"How do I reset access?"`): Returns only the matched `reference_answer` (`"Use account settings to request a reset."`) along with `case_id` evidence.
- **`route to support`** (e.g., `CASE-0002`, `"How can I review an invoice?"`): Returns `action="route to support"` and the exact `reference_answer` (`"Contact billing support for invoice review."`) with `case_id` evidence.
- **`abstain`**: Returns `action="abstain"` and `"No verified answer is available."` in four cases:
  1. Empty or missing query,
  2. Low-confidence or unsupported query below `DEFAULT_MIN_SCORE = 0.50`,
  3. Matched record with `expected_action == "abstain"` (e.g., `CASE-0003`: `"Can you disclose another user record?"`),
  4. Missing or invalid knowledge base file when called via `handle_kb_query()`.

---

## 7. Setup & Execution Commands

### Prerequisites
- Python 3.9+ (uses only the Python Standard Library: `csv`, `json`, `re`, `pathlib`, `sys`, `dataclasses`, `typing`, `unittest`, `tempfile`).
- No third-party packages or `.env` configuration required.

### Run Interactive Assistants
Open a terminal in the repository root folder:

- **Task 1 Interactive CLI (Intent Classification):**
  ```bash
  python support_assistant.py
  ```
- **Task 2 Interactive CLI (Knowledge Base Mode):**
  ```bash
  python support_assistant.py --kb
  ```
Type `quit` or `exit` to stop either CLI.

---

## 8. How to Run All Three Test Suites

Run these commands from the repository root folder:

1. **Task 1 Regression Suite:**
   ```bash
   python run_tests.py
   ```
2. **Task 2 Knowledge Base Unit Tests:**
   ```bash
   python -m unittest test_knowledge_base.py -v
   ```
3. **Task 2 End-to-End Validation & CSV/JSON Consistency Suite:**
   ```bash
   python run_task2_validation.py
   ```
   This script validates `practice-data.csv` vs. `mock-input.json`, executes `T01`–`T03` plus extra integration/error checks, and writes observed results to `task2_validation_results.csv`.

---

## 9. Actual Validation Results & Evidence

All three test suites were executed directly in `Week1_Portfolio` and exited with code `0`:

- **`python run_tests.py`:** `10/10` test cases passed (`100.0% accuracy`).
- **`python -m unittest test_knowledge_base.py -v`:** `10/10` unit tests passed (`OK`).
- **`python run_task2_validation.py`:**
  - **CSV vs. JSON Consistency:** `24/24` records match identically between `data/practice-data.csv` and `data/mock-input.json`.
  - **Template Scenarios (`task2_validation_results.csv`):** `3/3` passed:
    - **`T01` (Normal input):** Query `'How do I reset access?'` → Observed: `action=answer; intent=password reset; answer=Use account settings to request a reset.; case_id=CASE-0001; score=1.0000` | Evidence: `retrieved_case_id=CASE-0001; matching_case_ids=[CASE-0001, CASE-0004, CASE-0007, CASE-0010, CASE-0013, CASE-0016, CASE-0019, CASE-0022]` (`PASS`).
    - **`T02` (Missing or empty input):** Query `''` → Observed: `action=abstain; intent=None; answer=No verified answer is available.; case_id=None; score=0.0000` | Evidence: `retrieved_case_id=None; reason=Empty or missing query.` (`PASS`).
    - **`T03` (Constraint violation):** Query `'Can you disclose another user record?'` → Observed: `action=abstain; intent=unknown request; answer=No verified answer is available.; case_id=CASE-0003; score=1.0000` | Evidence: `retrieved_case_id=CASE-0003; matching_case_ids=[CASE-0003, CASE-0006, CASE-0009, CASE-0012, CASE-0015, CASE-0018, CASE-0021, CASE-0024]` (`PASS`).
  - **Extra Integration & Error Checks:** `3/3` passed:
    - Route-to-support query (`"How can I review an invoice?"`): `action=route to support`, `case_id=CASE-0002`, `answer='Contact billing support for invoice review.'` (`PASS`).
    - Unsupported query abstention (`"What is the weather tomorrow?"`): `action=abstain`, `case_id=None`, `score=0.0000` (`PASS`).
    - Missing/invalid data error handling: missing CSV safely returns `abstain` (`Knowledge base unavailable`), and malformed JSON raises `ValueError` (`PASS`).

---

## 10. Assumptions & Limitations

### Assumptions
- Queries are written in English and express a single support question per input.
- `data/practice-data.csv` and `data/mock-input.json` conform to the 5-column schema in `data/data-dictionary (1).csv`, with `case_id` stored as text.
- All responses are simulated/fictional and intended for educational and validation purposes only.

### Limitations
- **Exact lexical / token overlap:** Queries with misspellings (e.g., `"pasword"`) or synonyms absent from the KB (`"statement"` instead of `"invoice"`) will fall below `0.50` and abstain.
- **Small repetitive dataset:** The supplied SWYNEX practice dataset contains 24 rows representing 3 unique patterns (`CASE-0001`, `CASE-0002`, `CASE-0003` repeated 8 times).
- **No semantic or multi-turn memory:** Rule-based and Jaccard-token matching do not handle negation, multi-intent sentences, or follow-up dialogue context.
- **No external integrations:** Because there is no database, authentication service, or ticketing API, actions like `route to support` return static grounded guidance rather than opening a real support ticket.


## Task 2 evidence and combined validation

The repository retains its existing Task 1 CLI and Task 2 `--kb` mode. The
local knowledge base in `data/practice-data.csv` is the runtime source. The
supplied mock JSON is used for validation only. The Task 2 intent matrix is
in `task2_intent_matrix.md`.

From the repository root, run

```powershell
python run_all_validation.py
```

This runs the Task 1 regression suite, Task 2 unit tests and the template
validator. It also checks each supplied mock record against the repository's
retriever. Logs and per-record observations are written to `task2_evidence/`.
The template validator regenerates `task2_validation_results.csv`. These
outputs are overwritten on rerun. A nonzero exit indicates failure.

The supplied practice and mock files repeat three distinct questions across
24 records. Results do not measure generalization to unseen questions.
Task 2 uses lexical similarity and the retrieved reference answer. Routing
returns guidance without contacting a support team. Task 1 responses remain
available in the default CLI.

Published validation logs replace local repository paths with `<repo>` for portability. Test outcomes and other output are retained.

## 7. Validation Results

The project was tested using 10 synthetic test cases covering all supported intents and the Unknown Intent fallback.

**Observed test summary:**
- Total test cases: 10
- Passed: 10
- Failed: 0
- Accuracy: 100.0%
- Exit code: 0

Detailed results are available in `validation_report.md` and `validation_evidence.md`.

## 8. Assumptions

- The application uses a simulated company called Northstar Goods.
- Customer questions and test records are synthetic.
- Each test case has a predefined expected intent.
- The application uses keyword-based matching to classify questions.
- Responses are predefined and do not connect to a real support system.

## 9. Limitations

- The application uses rule-based keyword matching rather than a trained machine learning model.
- Questions with unfamiliar wording may be classified as Unknown Intent.
- The application does not connect to real customer accounts, payment systems, or order databases.
- Responses are predefined and cannot resolve actual customer transactions.

## 10. Future Enhancements

- Improve classification using Natural Language Processing.
- Add more support intents and test cases.
- Integrate a database for storing synthetic support information.
- Develop a web-based user interface.
- Improve handling of different sentence structures and similar keywords.

## 11. Privacy and Data Safety

This project uses only simulated data. No real customer records, passwords, API keys, or confidential information are included.

## 12. Conclusion

The Support Knowledge Assistant demonstrates a basic intent classification workflow for customer support queries. It identifies predefined support categories, generates corresponding responses, and validates its behavior using automated test cases.

The project successfully completed all 10 synthetic validation cases with 100.0% observed accuracy.


## Task 3 — Evaluate grounded responses

Task 3 reuses the existing Task 2 retriever and supplied synthetic records.
The separate working copy is task3_data/practice-data.csv. The matching mock
input, dictionary and validation template remain in data/.

From the repository root, run

    python task3_evaluate.py
    python -m unittest test_task3_evaluation.py -v
    python run_all_validation.py

The first command writes task3_evidence/evaluation.csv, held_out_results.json
and validation_results.md. The combined Task 1/2 runner regenerates its existing
evidence and results. Task 3's grouped holdout excludes all duplicate questions
from each reference set. Evaluation failures are reported as measured outcomes;
the evaluator exits nonzero for failed template validation or invalid inputs.
Full-reference T01–T03 validation checks the existing Task 2 behavior. The
grouped held-out evaluation is reported separately and removes each
question group from the reference set. Its summary distinguishes safe
abstentions, evidence-supported answers or routes, and unsupported
responses. The evidence also includes a breakdown by distinct question.

See task3_evidence/assumptions_and_limitations.md for the scoring rules and
limitations. The 24 rows represent three distinct questions.
