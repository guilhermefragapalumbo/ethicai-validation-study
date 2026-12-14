# Scoring rubric (0–5)

Text copied verbatim from the blank evaluator workbook (`materials/evaluator_workbooks/EthicAI_ExpertEval_E1.xlsx`, sheet `Instructions`, cells A3–A10, A15–A16). The five workbooks E1–E5 contain identical text; only the two sample headers differ.

## Study purpose (as shown to evaluators)

```text
This study investigates whether an AI system's compliance assessments of Machine Learning code align with expert human judgment. You will evaluate source code from two anonymised ML projects.

The project names and version history have been intentionally hidden. You do not need any prior knowledge of the specific project to evaluate its compliance.

Your evaluations are confidential. Estimated time: 60-90 minutes. You have [DEADLINE] to respond.
```

## How to complete the workbook

```text
This workbook contains 2 evaluation sheets:

  1.  Sample_1_Evaluation  ->  Complete this FIRST (20 compliance checks for Code Sample 1)
  2.  Sample_2_Evaluation  ->  Complete this SECOND (20 compliance checks for Code Sample 2)

Each sample also comes with a folder of Python source files (provided separately alongside this Excel file).

For each compliance check:
  a) Read the DESCRIPTION and WHAT TO LOOK FOR guidance
  b) Open the Python source files from the Sample folder provided alongside this Excel file
  c) Fill in: YOUR SCORE (0-5) and YOUR CONFIDENCE (1-5)
```

## SCORING RUBRIC  —  0 to 5 Scale

```text
  0 — NOT APPLICABLE
      The pipeline stage is outside this code's scope, OR the concept has no relevance to this
      domain (e.g. confusion matrix for a regression task). Use 0 when the check genuinely
      does not apply to the type of ML system being evaluated.

  1 — APPLICABLE but COMPLETELY ABSENT
      The stage IS relevant to this code's scope, but there is ZERO implementation of this
      specific check — not a single relevant function, import, or logic block.

  2 — BARELY PRESENT
      A few minimal constructs exist (e.g. one related function call), but key components
      are missing.

  3 — PARTIALLY IMPLEMENTED
      The check has some implementation, but two or more required elements are missing or
      inadequate.

  4 — MOSTLY IMPLEMENTED
      The check is largely complete — only one minor gap or improvement remains.

  5 — FULLY IMPLEMENTED
      Completely and correctly implemented with no significant improvements needed.
```

## NOTES ON SCORING

```text
  [NOT APPLICABLE] — Some checks may not apply to a specific task type
  (e.g. "ROC curves for a regression pipeline"). Use your judgment — if you agree, score 0.

  When in doubt between two scores, lean toward the lower one and note your reasoning
  in any free-text space available.
```

`[DEADLINE]` is a placeholder in the distributed workbooks; it was not filled in.
