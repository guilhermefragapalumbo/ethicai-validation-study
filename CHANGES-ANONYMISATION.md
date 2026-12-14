# Anonymisation changes

The human evaluation panel is small (38 evaluator IDs), so free-text profile answers could identify people. This file records every change made to the data before publication. No score, confidence value or analysis result was changed.

## 1. What was changed

Only one source file is affected: **`Expert_Evaluation_Analysis.xlsx`**. It is published as `original_spreadsheets/Expert_Evaluation_Analysis_anonymised.xlsx`. The other two spreadsheets (`EthicAI_Scan_Results_10projects_5runs.xlsx`, `LLM_vs_Expert_Comparison.xlsx`) contain no profile fields and are published byte-for-byte unchanged.

| Sheet | Original column | Published column | Change |
|---|---|---|---|
| `Evaluators` | `Role` (free text, 24 of 38 filled) | `Role_Group` | Grouped into 4 categories (§2). |
| `Evaluators` | `Specialisation` (free text, 18 of 38 filled) | — | **Removed.** It is not used in any analysis. |
| `Evaluators` | `Years_Exp` (number of years, 24 of 38 filled) | `Years_Exp_Band` | Banded (§3). |
| `Scores` | `Years_Exp` (the evaluator's value repeated on each score row) | `Years_Exp_Band` | Banded with the same rule. |

The CSV exports carry the same changes: `data/evaluators_profile.csv` (from `Evaluators`) and `data/raw/evaluator_scores.csv` (from `Scores`).

Every other cell of `Expert_Evaluation_Analysis.xlsx` is unchanged, in all 10 sheets. This was verified with a cell-by-cell comparison (value and type) of the original and the anonymised workbook. The removed column shifts the columns to its right one position to the left in `Evaluators`. Cell formatting may differ slightly, because the copy was written with `openpyxl`. Cell values do not.

## 2. Role → Role_Group

The rules were applied to the original free-text answers, in this order:

1. Empty → **Not reported**
2. Refers to doctoral studies → **Researcher/academic** (decided by the author)
3. Mentions research or a professorship → **Researcher/academic**
4. Mentions being a student (any level, any language) → **Student**
5. Mentions an engineering, developer or consultant role → **Industry practitioner**

Every non-empty answer matched one of these rules; none was left unassigned. Result:

| Role_Group | Evaluator IDs |
|---|---:|
| Student | 11 |
| Researcher/academic | 7 |
| Industry practitioner | 6 |
| Not reported | 14 |
| **Total** | **38** |

The original free-text answers are not reproduced anywhere in this repository, including this file.

## 3. Years_Exp → Years_Exp_Band

| Original value (years) | Band |
|---|---|
| < 1 | `<1` |
| 1 to 2 | `1-2` |
| 3 to 5 | `3-5` |
| > 5 | `>5` |
| empty | empty (not reported) |

All reported values fall in one of these intervals; no value lies between 2 and 3. The original analysis had already converted months to years. Bands are written with ASCII characters (`1-2`, `3-5`) for portability.

| Band | Evaluator IDs | Score rows |
|---|---:|---:|
| `<1` | 2 | 60 |
| `1-2` | 11 | 460 |
| `3-5` | 8 | 340 |
| `>5` | 3 | 160 |
| empty | 14 | 520 |

## 4. Fields kept unchanged

`Evaluator_ID` (EV-01 to EV-38, assigned in an arbitrary order and not linked to identities here), `Team_Size`, `Degree_Level` (already normalised to BSc / MSc / PhD / PhD (in progress)), `MLOps_Familiarity`, `Ethics_Familiarity`, `Mean_Familiarity`, `N_Projects`, `Mean_Score_Given`, `Mean_Confidence_Given`, `Profile_Empty`.

## 5. What is not published at all

- The completed evaluator workbooks (`EthicAI_ExpertEval_E1–E5.xlsx` as returned by evaluators). Only the blank workbooks are in `materials/evaluator_workbooks/`. They were checked: every profile and score cell is empty.
- The profile answers to *Name / Anonymous Identifier*, *Institution / Organisation*, *Primary Programming Languages* and *Additional Comments*. These were never carried into the analysis workbook.

## 6. Checks performed

- All sheets of the three spreadsheets, Notes sheets included, were searched for names, e-mail addresses, institutions, web addresses and dates of birth. Only the profile columns above contained personal free text. The `Note` column of `Scores` holds only two fixed analyst texts about data handling. The scan workbook's Notes contain scan dates and the name of the scan database, not personal data.
- The file properties of every `.xlsx` (creator, last modified by) and any cell comments were checked. No personal names were found.
- The 24 Python artefacts were written for the study and contain no personal data.

## 7. Consequences for reproducibility

- **Expertise Moderator, years of experience.** The high/low split (≥ 3 vs < 3 years) is still reproducible from the bands, because the band boundaries coincide with it. The Spearman correlation between years of experience and agreement (sheet `Expertise Moderator`, columns `Spearman rho` / `Spearman p`) used exact years and cannot be recomputed from the published data. Its published values are kept unchanged.
- **Notes sheet.** The `Notes` sheet of the evaluator workbook still says "Years_Exp parsed to a number". This cell was left unchanged as part of the original record; the released column contains bands.
- No other published result depends on the changed fields.

## 8. Residual risk

Uniqueness was measured on the published profile fields. On the combination *Role_Group* + *Years_Exp_Band* + *Degree_Level*, 10 of the 38 evaluator IDs are unique within the panel. Adding the two familiarity ratings raises this to 23. Someone who already knows that a particular person took part, and knows their profile, could therefore narrow that person down to an evaluator ID. They would then learn that person's scores and confidence ratings. These are ratings of synthetic research code, not sensitive personal data. No field allows identification by someone who does not already know the person's profile.
