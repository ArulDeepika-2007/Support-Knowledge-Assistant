# Task 3 assumptions and limitations

The supplied practice CSV contains 24 records but only three distinct questions.
The supplied mock JSON mirrors these records. The existing data directory
contains the matching dictionary, mock input and validation template.

Each fold holds out every row with the same normalized question. Retrieval uses
only the remaining records. No new questions or reference answers are added.
This evaluates the existing Task 2 retriever without changing its behavior.
The repeated rows are not independent observations.

Correctness requires the expected action and exact reference answer plus
grounding. For answer and route actions, the selected case ID must be in the
remaining reference set, cited, and match the expected intent, action and
answer. An abstention with the standard fallback is grounded when it has no
citation or a matching citation. An unsupported response never scores correct.
Reference evidence availability is checked against the supplied labels and
remaining records, independently of the retriever's similarity score.

The evaluation reports action correctness, exact answer match, evidence
availability, citation support, abstention and combined correctness separately.
Counts are reported over rows, with the number of distinct questions shown.
The grouped split can remove all relevant evidence, so a justified abstention
may fail the supplied answer or routing label. This is an intentional distinction
between safe abstention and matching the reference label.

T01 and T03 use the supplied answer and abstain records against the full
reference set. T02 uses the existing Task 2 empty-input fallback contract.
The template tests and held-out evaluation serve different purposes.

The dataset is too small to estimate performance on general customer questions.
Lexical retrieval may select an unrelated record, and ties select the first
highest-scoring record. No independent external evaluation data is available.

Correctness percent is 100 times correct rows divided by evaluated rows.
Action accuracy uses action-correct rows in the same formula. Percentages
are rounded to two decimal places. Each held-out row is executed separately.

Reporting categories partition all responses. Safe abstentions are abstain
responses accepted by the existing grounding check. Evidence-supported answers
include answer and route-to-support responses with matching cited support.
All remaining responses are unsupported. These categories do not change the
correctness score. The per-record grounded flag includes safe abstentions.
The question-group breakdown reports action matches, correctness failures and
abstentions for each normalized question. Full-reference T01–T03 validation
is separate from the grouped held-out results.
