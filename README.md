# Support Knowledge Assistant
### SWYNEX Internship Project – Define Support Intents and Test Cases

## 1. Project Overview

The Support Knowledge Assistant is a Python-based simulated customer support application developed as part of the SWYNEX internship task.

The application identifies the intent behind a customer's question and provides a predefined response based on the detected category.

The project uses a simulated company named **Northstar Goods**. All sample questions, responses, and test data are synthetic and do not represent real customer information.

## 2. Project Objectives

- Identify common customer support intents.
- Classify customer questions into predefined categories.
- Provide relevant responses for recognized intents.
- Handle unrecognized questions using an Unknown Intent fallback.
- Validate the classification system using test cases.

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
