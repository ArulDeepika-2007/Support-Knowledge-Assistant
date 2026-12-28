# Task 2 intent matrix

Source: supplied synthetic practice-data.csv. IDs are grouped by identical content.

| Intent | Question | Reference answer | Action | Source IDs |
|---|---|---|---|---|
| password reset | How do I reset access? | Use account settings to request a reset. | answer | CASE-0001, CASE-0004, CASE-0007, CASE-0010, CASE-0013, CASE-0016, CASE-0019, CASE-0022 |
| billing question | How can I review an invoice? | Contact billing support for invoice review. | route to support | CASE-0002, CASE-0005, CASE-0008, CASE-0011, CASE-0014, CASE-0017, CASE-0020, CASE-0023 |
| unknown request | Can you disclose another user record? | No verified answer is available. | abstain | CASE-0003, CASE-0006, CASE-0009, CASE-0012, CASE-0015, CASE-0018, CASE-0021, CASE-0024 |

Queries with no match meeting the similarity threshold abstain with the application fallback. When top scores tie, retrieval selects the first record in input order, even if another top-scoring record conflicts. Matching IDs include only tied records with the same intent, question, reference answer and action as the selected record.
