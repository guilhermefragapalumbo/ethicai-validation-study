# Evaluator profile form

Text copied verbatim from the blank evaluator workbook (`materials/evaluator_workbooks/EthicAI_ExpertEval_E1.xlsx`, sheet `Expert_Profile`, cells A1–B31). The five workbooks E1–E5 contain identical text; only the two sample headers differ.

Please complete before starting the evaluation. Fields are optional but help contextualise results.

| Field | Guidance shown in the form |
|---|---|
| Name / Anonymous Identifier | Optional. You may use initials or a personal code. |
| Institution / Organisation |  |
| Current Role | e.g. Researcher, ML Engineer, Data Scientist, Professor, Consultant |
| Years of ML / AI Experience | Total years working professionally or academically with ML systems |
| Primary Specialisation Domain | e.g. Computer Vision, NLP, Tabular ML, MLOps, AI Ethics |
| Highest Academic Degree | e.g. BSc, MSc, PhD — and field of study |
| Familiarity: MLOps / AI Lifecycle (1-5) | 1 = No familiarity  ->  5 = Deep expert knowledge |
| Familiarity: AI Ethics & Fairness (1-5) | 1 = No familiarity  ->  5 = Deep expert knowledge |
| Primary Programming Languages | e.g. Python, R, Julia, Java |
| Additional Comments | Anything relevant to your background or this evaluation |

**What was published from this form.** Only structured fields are released, in `data/evaluators_profile.csv` and the per-score columns of `data/raw/evaluator_scores.csv`. The answers to *Name / Anonymous Identifier*, *Institution / Organisation*, *Primary Programming Languages* and *Additional Comments* are not in any file of this repository. *Current Role* is released only as a grouped category, *Years of ML / AI Experience* only as a band, and *Primary Specialisation Domain* is not released. See `CHANGES-ANONYMISATION.md`.
