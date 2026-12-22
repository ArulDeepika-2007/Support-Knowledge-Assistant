# Validation Evidence — Support Knowledge Assistant (Simulated)

## Execution Details
- **Project Folder:** `C:\Users\aruld\OneDrive\Desktop\Support_Knowledge_Assistant`
- **Command Executed:** `python run_tests.py`
- **Test Input File:** `test_cases.csv`
- **Exit Code:** `0`

---

## Overall Test Summary
- **Total test cases:** 10
- **Test results:** 10 passed, 0 failed
- **Accuracy:** 100% (`100.0%` reported by `run_tests.py`)

---

## Observed Test Cases (`test_cases.csv` via `run_tests.py`)

All inputs below are **synthetic** sample queries from `test_cases.csv`, and all observed intents come directly from running `python run_tests.py`:

| Test ID | Synthetic Input | Expected Intent | Observed Intent | Pass/Fail Status |
| :--- | :--- | :--- | :--- | :--- |
| `T01` | I forgot my password and need to reset it. | Password Reset | Password Reset | PASS |
| `T02` | Where is my order? Can I get a tracking number? | Order Tracking | Order Tracking | PASS |
| `T03` | My item arrived damaged and I want a refund. | Refund Request | Refund Request | PASS |
| `T04` | My account is locked and I cannot sign in. | Account Access | Account Access | PASS |
| `T05` | My credit card was declined at checkout. | Payment Issue | Payment Issue | PASS |
| `T06` | How can I talk to a human support agent? | Contact Support | Contact Support | PASS |
| `T07` | My password reset link expired, please send another. | Password Reset | Password Reset | PASS |
| `T08` | Has my package shipped yet? When will it arrive? | Order Tracking | Order Tracking | PASS |
| `T09` | I saw a double charge on my latest invoice. | Payment Issue | Payment Issue | PASS |
| `T10` | What are your holiday store hours in December? | Unknown Intent | Unknown Intent | PASS |

---

## Raw Terminal Output (`python run_tests.py`)

```text
========================================================================
Running Validation Tests: Support Knowledge Assistant (Simulated)
========================================================================
[PASS] T01: "I forgot my password and need to reset it."
       Expected: Password Reset | Predicted: Password Reset
[PASS] T02: "Where is my order? Can I get a tracking number?"
       Expected: Order Tracking | Predicted: Order Tracking
[PASS] T03: "My item arrived damaged and I want a refund."
       Expected: Refund Request | Predicted: Refund Request
[PASS] T04: "My account is locked and I cannot sign in."
       Expected: Account Access | Predicted: Account Access
[PASS] T05: "My credit card was declined at checkout."
       Expected: Payment Issue | Predicted: Payment Issue
[PASS] T06: "How can I talk to a human support agent?"
       Expected: Contact Support | Predicted: Contact Support
[PASS] T07: "My password reset link expired, please send another."
       Expected: Password Reset | Predicted: Password Reset
[PASS] T08: "Has my package shipped yet? When will it arrive?"
       Expected: Order Tracking | Predicted: Order Tracking
[PASS] T09: "I saw a double charge on my latest invoice."
       Expected: Payment Issue | Predicted: Payment Issue
[PASS] T10: "What are your holiday store hours in December?"
       Expected: Unknown Intent | Predicted: Unknown Intent
------------------------------------------------------------------------
Summary: 10/10 test cases passed (100.0% accuracy)
========================================================================
```

---

## Screenshot & Visual Evidence Note
- No screenshots are attached or fabricated in this document.
- **Terminal screenshots should be captured separately as evidence** by running `python run_tests.py` (and optionally `python support_assistant.py` for an interactive CLI session) inside `C:\Users\aruld\OneDrive\Desktop\Support_Knowledge_Assistant`.
