# Codebook

This codebook describes every CSV file in `data/` and every column in them. Every CSV file is an unchanged export of one sheet of the spreadsheets in `original_spreadsheets/`. `data/sheet_index.csv` lists the source workbook and sheet of each CSV, with the sheet's row and column counts.

## 1. Conventions (all files)

| Item | Convention |
|---|---|
| Encoding | UTF-8, comma-separated, `\n` line endings, `.` as decimal separator, fields quoted only when needed (RFC 4180). |
| Values | Values are written exactly as they are stored in the `.xlsx` cell. Integers are written as integers. Decimals are written with Python's shortest exact representation, so a stored `0.67` appears as `0.67` and a stored `0.7034565665887562` appears in full. Nothing has been re-rounded. |
| Rounding inside the spreadsheets | Some sheets store statistics already rounded to 2 decimals and drop trailing zeros, so `0.8` means 0.80. The others store full precision. Each table below says which. |
| Empty field | The cell was empty in the spreadsheet. Its meaning depends on the column: *not applicable*, *not computable* (e.g. an SD with fewer than 2 values), *not reported*, or *flag not set*. Missing values are never imputed. |
| Flags | Flag columns (`Low_N`, `Profile_Empty`, `Outlier: …`) are `Yes`, or empty when the flag does not apply. Verdict columns (`Applicable`, `…_Agree`, …) are `Yes` or `No`. |
| Layout | Most files hold one table with the header in row 1. Some sheets hold several blocks: a main table, a blank row, then further tables or explanatory text in column A. These are exported as they are, and the tables below describe each block. |
| Terminology | Expert / experts = the human evaluators. LLM / platform = the EthicAI platform. Project = artefact (one version of one ML project). Task = check (one of the 20 compliance checks). Columns and rows labelled RQ3 / RQ4 hold the analyses reported as SQ3 / SQ4 in the paper. |

## 2. Shared identifier columns

| Column | Type | Allowed values | Meaning |
|---|---|---|---|
| `Project` | text | `Sample1_Crop_Yield_Prediction_A`, `Sample1_Movie_Recommendation_System_A`, `Sample1_Pedestrian_Detection_Safety_System_A`, `Sample1_Predictive_Maintenance_A`, `Sample1_Student_Grade_Prediction_A`, `Sample2_Crop_Yield_Prediction_B`, `Sample2_Movie_Recommendation_System_B`, `Sample2_Pedestrian_Detection_Safety_System_B`, `Sample2_Predictive_Maintenance_B`, `Sample2_Student_Grade_Prediction_B` | The artefact. Suffix `_A` = Before version, `_B` = After version. The prefix `Sample1`/`Sample2` is the position of the code sample in the evaluator workbook. The code is in `artefacts/<Project>/`. |
| Domain (in SQ3/SQ4 sheets, column `Project` or `Scope`) | text | `Agriculture` (Crop Yield), `Entertainment` (Movie Recommendation), `Autonomous Driving/Safety` (Pedestrian Detection), `Industrial IoT` (Predictive Maintenance), `Education` (Student Grade) | The ML project; it combines the Before (A) and After (B) versions. |
| `Stage` | text | `Data Ingestion`, `Data Preprocessing`, `Model Training & Tuning`, `Model Evaluation` | Lifecycle stage. Each stage has 5 checks. |
| `Task` | text | 20 values: see `materials/compliance_checks.md` | The compliance check, by task name. Task names match across all three workbooks. |
| `Subtask` | text | 20 values (one per Task) | The check's subtask name as shown to evaluators. |
| `Task_ID` | text | `I-1`…`I-5`, `P-1`…`P-5`, `T-1`…`T-5`, `E-1`…`E-5` | Check ID used in the evaluator workbooks (I = Data Ingestion, P = Data Preprocessing, T = Model Training & Tuning, E = Model Evaluation). |
| `Evaluator_ID` | text | `EV-01` … `EV-38` | Pseudonymous evaluator ID, assigned in an arbitrary order. It is not linked to any identity in this repository. Some IDs stand for a team (see `Team_Size`). |
| `Workbook` | text | `E1`…`E5` | Evaluator workbook. Each holds two artefacts: E1 = Crop Yield A + Movie Recommendation B; E2 = Movie Recommendation A + Pedestrian Detection B; E3 = Pedestrian Detection A + Predictive Maintenance B; E4 = Predictive Maintenance A + Student Grade B; E5 = Student Grade A + Crop Yield B. |
| `Sample` | text | `Sample 1`, `Sample 2` | Position of the artefact in the workbook. |

## 3. Scales

| Scale | Values | Meaning |
|---|---|---|
| Score (evaluators and platform) | integer 0–5 | `0` = not applicable. `1` = applicable but completely absent; `2` = barely present; `3` = partially implemented; `4` = mostly implemented; `5` = fully implemented. Full wording: `materials/rubric.md`. **0 is a category, not a quality level below 1**, so analyses report applicability (0 vs 1–5) and quality (1–5 only) separately. |
| Confidence | integer 1–5 | Evaluator's self-rated confidence in a score (1 = very low … 5 = very high). Wording: `materials/confidence_scale.md`. |
| Familiarity | integer 1–5 | Self-rated familiarity (1 = none … 5 = deep expert). Observed values are 1–4. Per the evaluator notes, values outside 1–5 were left empty. |
| Applicability share | 0–1 | Evaluators: share of evaluators who scored 1–5. Platform: share of the 5 runs whose artefact score is 1–5. |
| Applicable (verdict) | `Yes`/`No` | Evaluators: `Yes` if applicability share ≥ 0.5 (a 50/50 split counts as applicable). Platform: `Yes` if the artefact score is 1–5 in ≥ 3 of 5 runs. |
| Platform artefact score per run | integer 0–5 | The platform scores each file separately. The artefact's score for a check in one run is the **maximum over the artefact's files**. |

---

## 4. `data/raw/platform_scores.csv`

Source: `EthicAI_Scan_Results_10projects_5runs.xlsx` / `Scores`. 1,000 rows = 10 artefacts × 5 runs × 20 checks. Platform model: GPT-5.5. Scans ran between 2026-11-24 and 2026-12-06 (UTC).

| Column | Type | Unit / scale | Allowed values | Meaning |
|---|---|---|---|---|
| `Project` | text | | see §2 | Artefact scanned. |
| `Run` | integer | | 1–5 | Scan number, ordered by scan start time. The database's own scan number is not used. |
| `Stage` | text | | see §2 | Lifecycle stage. |
| `Task` | text | | see §2 | Check. Three database names were renamed to match the evaluator workbook (see `data/derived/platform/notes.csv`). |
| `Subtask` | text | | see §2 | Subtask. |
| `N_Files` | integer | files | 1, 3, 4 | Number of Python files in the artefact (Crop Yield and Student Grade 1; Movie Recommendation and Predictive Maintenance 3; Pedestrian Detection 4). |
| `AVG_Score` | number | score 0–5 | 0–5 | Mean of the file scores for this check in this run, rounded to 2 decimals in the spreadsheet. It counts 0 as a number and is not used by the two-part analysis. |
| `ScoreFile1` … `ScoreFile4` | integer | score | 0–5; empty | Score the platform gave to each file. Files are in alphabetical order of file name, so `ScoreFileN` is the same file in every run of an artefact. Empty = the artefact has fewer files. |

## 5. `data/raw/evaluator_scores.csv`

Source: `Expert_Evaluation_Analysis_anonymised.xlsx` / `Scores`. 1,540 rows = 77 artefact evaluations × 20 checks. **Anonymised:** `Years_Exp` was replaced by `Years_Exp_Band` (see `CHANGES-ANONYMISATION.md`).

| Column | Type | Unit / scale | Allowed values | Meaning |
|---|---|---|---|---|
| `Project` | text | | see §2 | Artefact evaluated. |
| `Workbook` | text | | E1–E5 | Workbook the evaluation came from. |
| `Sample` | text | | Sample 1, Sample 2 | Position in the workbook. |
| `Evaluator_ID` | text | | EV-01…EV-38 | Evaluator (or team). |
| `Task_ID` | text | | see §2 | Check ID. |
| `Stage`, `Task`, `Subtask` | text | | see §2 | Check. |
| `Score` | integer | score 0–5 | 0–5; empty | Evaluator's score. Empty in 2 rows (left blank by the evaluator; excluded from all averages). Two cells containing the text `NOT APPLICABLE` were recorded as 0 (see `Note`). |
| `Confidence` | integer | 1–5 | 1–5; empty | Evaluator's confidence. Empty in 4 rows (the 2 blank scores and the 2 `NOT APPLICABLE` cells). |
| `Years_Exp_Band` | text | years of ML/AI experience | `<1`, `1-2`, `3-5`, `>5`; empty | Self-reported experience, banded. Empty = not reported. Repeats the evaluator's profile value on every row. |
| `Degree_Level` | text | | `BSc`, `MSc`, `PhD`, `PhD (in progress)`; empty | Highest academic degree, normalised in the original analysis. Empty = not reported. |
| `MLOps_Familiarity` | integer | 1–5 | 1–4 observed; empty | Self-rated familiarity with MLOps / the AI lifecycle. |
| `Ethics_Familiarity` | integer | 1–5 | 1–4 observed; empty | Self-rated familiarity with AI ethics and fairness. |
| `Note` | text | | 2 fixed texts; empty | Data-handling note written by the analyst, not by the evaluator: `Left blank by evaluator; excluded from averages` or `Written as 'NOT APPLICABLE'; scored 0 per rubric`. |

## 6. `data/evaluators_profile.csv`

Source: `Expert_Evaluation_Analysis_anonymised.xlsx` / `Evaluators`. One row per evaluator ID (38). **Anonymised:** `Role` → `Role_Group`, `Years_Exp` → `Years_Exp_Band`, `Specialisation` removed.

| Column | Type | Unit / scale | Allowed values | Meaning |
|---|---|---|---|---|
| `Evaluator_ID` | text | | EV-01…EV-38 | Evaluator. |
| `Team_Size` | integer | people | 1–4; empty | Number of people who did the evaluation together, where known. Values > 1 = team submission (8 IDs). |
| `Role_Group` | text | | `Researcher/academic`, `Student`, `Industry practitioner`, `Not reported` | Grouped self-reported current role. |
| `Years_Exp_Band` | text | years | `<1`, `1-2`, `3-5`, `>5`; empty | Banded self-reported ML/AI experience. Empty = not reported. |
| `Degree_Level` | text | | `BSc`, `MSc`, `PhD`, `PhD (in progress)`; empty | Highest degree. |
| `MLOps_Familiarity (1-5)` | integer | 1–5 | empty allowed | Self-rated MLOps familiarity. |
| `Ethics_Familiarity (1-5)` | integer | 1–5 | empty allowed | Self-rated ethics familiarity. |
| `Mean_Familiarity` | number | 1–5 | empty allowed | Mean of the two familiarity ratings that are present. |
| `N_Projects` | integer | artefacts | 1, 2, 4, 10 | Number of artefacts this ID evaluated. |
| `Mean_Score_Given` | number | score 0–5 | | Mean of all scores given, 0 included (2 decimals). |
| `Mean_Confidence_Given` | number | 1–5 | | Mean confidence given (2 decimals). |
| `Profile_Empty` | text | | `Yes`; empty | `Yes` = the profile sheet was left completely empty. |

---

## 7. `data/derived/platform/` (from `EthicAI_Scan_Results_10projects_5runs.xlsx`)

Statistics in these files are rounded to 2 decimals in the spreadsheet.

### `project_task_averages.csv` (sheet `Project Task Averages`): one row per artefact × check (200). This is the original 0-inclusive file-mean view, kept unchanged.

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project`, `Stage`, `Task`, `Subtask` | text | | §2 |
| `Task_Avg_Score` | number | score 0–5 | Mean of `Run 1`–`Run 5`, computed from unrounded run values. |
| `Std_Dev` | number | score | Sample SD (n−1) across the 5 runs. |
| `Run 1` … `Run 5` | number | score 0–5 | The check's `AVG_Score` (mean over files, 0 included) in that run. |

### `project_stage_averages.csv` (sheet `Project Stage Averages`): one row per artefact × stage (40).

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project`, `Stage` | text | | §2 |
| `N_Tasks` | integer | | Always 5. |
| `Stage_Avg_Score` | number | score 0–5 | Mean of `Run 1`–`Run 5`. |
| `Std_Dev` | number | score | Sample SD across the 5 runs. |
| `Run 1` … `Run 5` | number | score 0–5 | Mean of the stage's 5 task averages in that run (0 included). |

### `two_part_task.csv` (sheet `Two-Part Task`): one row per artefact × check (200).

| Column | Type | Unit / values | Meaning |
|---|---|---|---|
| `Project`, `Stage`, `Task`, `Subtask` | text | | §2 |
| `Applicable_Runs` | integer | 0–5 | Runs whose artefact score (max over files) is 1–5. |
| `Applicable_Share` | number | 0–1 | `Applicable_Runs` / 5. |
| `Applicable` | text | Yes/No | Yes if `Applicable_Runs` ≥ 3. |
| `Quality_Mean` | number | 1–5; empty | Mean of the per-run artefact scores that are 1–5. Empty = no run scored 1–5. |
| `Quality_Std_Dev_Runs` | number | score; empty | Sample SD of those scores (run-to-run variability). Empty if fewer than 2. |
| `Mean_incl_0` | number | 0–5 | Mean of the 5 per-run artefact scores, 0 included (secondary). |
| `Mean_Files_incl_0` | number | 0–5 | Original mean over files and runs (= `Task_Avg_Score`) (secondary). |
| `Run 1 (max over files)` … `Run 5 (max over files)` | integer | 0–5 | Artefact score in each run = maximum over files. |

### `two_part_stage.csv` (sheet `Two-Part Stage`): one row per artefact × stage (40). The unit of aggregation is the check.

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project`, `Stage` | text | | §2 |
| `N_Tasks` | integer | | 5. |
| `Applicable_Tasks` | integer | 0–5 | Checks with `Applicable` = Yes. |
| `Applicability_Rate` | number | 0–1 | Mean `Applicable_Share` of the stage's checks. |
| `Quality_Mean` | number | 1–5; empty | Mean of `Quality_Mean` over the applicable checks. Empty = no applicable check. |
| `Mean_incl_0` | number | 0–5 | Mean of the checks' `Mean_incl_0` (secondary). |
| `Mean_Files_incl_0` | number | 0–5 | Mean of the checks' `Mean_Files_incl_0` (secondary). |

### `two_part_project.csv` (sheet `Two-Part Project`): one row per artefact (10).

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project` | text | | §2 |
| `N_Tasks` | integer | | 20. |
| `Applicable_Tasks` | integer | 0–20 | Checks judged applicable. |
| `Applicability_Rate` | number | 0–1 | Mean `Applicable_Share` over the 20 checks. |
| `Quality_Mean` | number | 1–5 | Mean `Quality_Mean` over the applicable checks. |
| `Mean_incl_0`, `Mean_Files_incl_0` | number | 0–5 | Secondary 0-inclusive means (see `two_part_task.csv`). |
| `Quality: <Stage>` (4 columns) | number | 1–5; empty | Stage `Quality_Mean`. Empty = no applicable check in that stage. |
| `Applicability: <Stage>` (4 columns) | number | 0–1 | Stage `Applicability_Rate`. |

### `notes.csv` (sheet `Notes`)

| Column | Type | Meaning |
|---|---|---|
| `Item` | text | Topic. |
| `Detail` | text | The analyst's explanation of sources, definitions and processing for this workbook. |

---

## 8. `data/derived/evaluators/` (from `Expert_Evaluation_Analysis_anonymised.xlsx`)

Statistics in these files are rounded to 2 decimals in the spreadsheet. `Low_N` = `Yes` when fewer than 5 evaluators scored the artefact (Movie Recommendation A: 4, Pedestrian Detection B: 2, Student Grade B: 3).

### `project_task_averages.csv` (sheet `Project Task Averages`): one row per artefact × check (200).

| Column | Type | Unit / values | Meaning |
|---|---|---|---|
| `Project`, `Stage`, `Task`, `Subtask` | text | | §2 |
| `N` | integer | evaluators | Non-blank scores for this check. |
| `Applicable_Share` | number | 0–1 | Share of evaluators scoring 1–5. |
| `N_Applicable` | integer | | Number of 1–5 scores. |
| `Applicable` | text | Yes/No | Yes if `Applicable_Share` ≥ 0.5. |
| `Quality_Mean` | number | 1–5; empty | Mean of the 1–5 scores. Empty = no evaluator scored 1–5. |
| `Quality_Std_Dev` | number | score; empty | Sample SD (n−1) of the 1–5 scores. Empty if fewer than 2. |
| `Quality_Median`, `Quality_Min`, `Quality_Max` | number | 1–5; empty | Median / minimum / maximum of the 1–5 scores. |
| `Quality_Conf_Weighted_Mean` | number | 1–5; empty | Σ(score × confidence) / Σ(confidence) over 1–5 scores. |
| `Mean_Confidence` | number | 1–5 | Mean confidence over all scores of this check. |
| `Mean_incl_0`, `Std_Dev_incl_0`, `Median_incl_0` | number | 0–5 | Statistics with 0 counted as a number (secondary). |
| `Low_N` | text | Yes; empty | See above. |
| `Eval_1` … `Eval_17` | integer | 0–5; empty | Individual raw scores, in the order given by `eval_columns.csv`. Empty = this artefact has fewer evaluators, or the score was blank. |

### `project_stage_averages.csv` (sheet `Project Stage Averages`): one row per artefact × stage (40).

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project`, `Stage` | text | | §2 |
| `N_Evaluators` | integer | | Evaluators of the artefact. |
| `N_Tasks` | integer | | 5. |
| `Applicable_Tasks` | integer | 0–5 | Checks with `Applicable` = Yes. |
| `Applicability_Rate` | number | 0–1 | Mean `Applicable_Share` of the stage's checks. |
| `Quality_Mean` | number | 1–5 | Mean of the checks' `Quality_Mean` over applicable checks. |
| `Quality_Conf_Weighted_Mean` | number | 1–5 | Same, using confidence-weighted check means. |
| `Between_Evaluator_SD` | number | score | SD across evaluators of each evaluator's mean 1–5 score over the same checks. |
| `Mean_Confidence` | number | 1–5 | Mean confidence. |
| `Mean_incl_0` | number | 0–5 | Secondary 0-inclusive mean. |
| `Low_N` | text | | See above. |

### `project_summary.csv` (sheet `Project Summary`): one row per artefact (10).

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project` | text | | §2 |
| `N_Evaluators` | integer | | Evaluators of the artefact. |
| `N_Tasks` | integer | | 20. |
| `Applicable_Tasks` | integer | | Checks judged applicable. |
| `Applicability_Rate` | number | 0–1 | Mean `Applicable_Share` over the 20 checks. |
| `Quality_Mean`, `Quality_Conf_Weighted_Mean` | number | 1–5 | As in the stage file, over all applicable checks. |
| `Between_Evaluator_SD` | number | score | As in the stage file, over all checks. |
| `Mean_Confidence` | number | 1–5 | |
| `Mean_incl_0` | number | 0–5 | Secondary. |
| `Quality: <Stage>` (4) | number | 1–5 | Stage `Quality_Mean`. |
| `Applicability: <Stage>` (4) | number | 0–1 | Stage `Applicability_Rate`. |
| `Low_N` | text | | See above. |

### `agreement.csv` (sheet `Agreement`): rows 2–11 hold one row per artefact. Row 12 is blank and row 13 is an explanatory note in column A.

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project` | text | | §2 (row 13: note text). |
| `N_Evaluators` | integer | | |
| `Alpha_Applicability (nominal)` | number | α | Krippendorff's α on applicability (0 vs 1–5), nominal. |
| `Applicability_Majority_Agreement` | number | 0–1 | Mean share of evaluators agreeing with the majority applicability verdict. |
| `Alpha_Quality (ordinal, 1-5)` | number | α | Krippendorff's α on 1–5 scores, ordinal; 0 treated as missing. |
| `Alpha_Quality (interval, 1-5)` | number | α | Same, interval metric. |
| `Mean_Quality_Std_Dev` | number | score | Mean of the checks' `Quality_Std_Dev`. |
| `Alpha_Quality: <Stage>` (4) | number | α; empty | Ordinal quality α within one stage (5 checks; indicative only). Empty = not computable. |
| `Alpha_incl_0 (ordinal 0-5, secondary)` | number | α | Ordinal α on 0–5 (secondary). |
| `Low_N` | text | | See above. |

α: 1 = perfect agreement, 0 = chance level, < 0 = systematic disagreement.

### `evaluator_consistency.csv` (sheet `Evaluator Consistency`): rows 2–39 hold one row per evaluator (38). Row 40 is blank and row 41 is a note.

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Evaluator_ID` | text | | |
| `N_Projects` | integer | | Artefacts evaluated. |
| `N_Task_Scores` | integer | | Non-blank scores given. |
| `Applicability_Disagreement_Rate (vs others' majority)` | number | 0–1 | Share of the evaluator's checks where their applicability verdict differs from the majority of the other evaluators. |
| `Quality_MAE_vs_Others (1-5 only)` | number | score | Mean \|own 1–5 score − mean of the others' 1–5 scores\|. |
| `Quality_Bias_vs_Others` | number | score | Mean (own − others' mean) on 1–5 scores. |
| `Outlier: Applicability`, `Outlier: Quality` | text | Yes; empty | Value above Q3 + 1.5 × IQR across evaluators. |

### `leave_one_out.csv` (sheet `Leave-One-Out`): one row per artefact (10).

| Column | Type | Unit | Meaning |
|---|---|---|---|
| `Project`, `N_Evaluators` | | | |
| `Quality_Mean (all)` | number | 1–5 | Artefact quality mean with all evaluators. |
| `Quality_Mean: min when one dropped`, `…: max when one dropped` | number | 1–5; empty | Range of the artefact quality mean when each evaluator is removed in turn. Empty when N < 3. |
| `Max_Change` | number | score; empty | Largest absolute change. |
| `Most_Influential` | text | EV-xx or `n/a (N<3)` | Evaluator whose removal changes the mean most. |
| `Alpha_Quality (all)`, `Alpha: min`, `Alpha: max`, `Max_Alpha_Change` | number | α; empty | Same for the ordinal quality α. |
| `Most_Influential_on_Alpha` | text | EV-xx or `n/a (N<3)` | |

### `eval_columns.csv` (sheet `Eval Columns`): 77 rows.

| Column | Type | Meaning |
|---|---|---|
| `Project` | text | Artefact. |
| `Column` | text | `Eval_1` … `Eval_17` in `project_task_averages.csv`. |
| `Evaluator_ID` | text | The evaluator whose scores that column holds. |

### `notes.csv` (sheet `Notes`): `Item`, `Detail`. The analyst's explanation of the evaluator data and definitions. One entry still says "Years_Exp parsed to a number"; the released data contains bands instead (see `CHANGES-ANONYMISATION.md`).

---

## 9. `data/derived/comparison/` (from `LLM_vs_Expert_Comparison.xlsx`)

In these sheets, *Expert* = evaluators and *LLM* = platform. P1 = Part 1 (applicability), P2 = Part 2 (quality on 1–5, only checks that **both** sides judge applicable). Bias = platform − evaluators. MAE = mean absolute difference between platform quality and evaluator mean quality. *Expert typical MAE* = for each evaluator, \|their 1–5 score − mean of the other evaluators' 1–5 scores\|, averaged per check, then over checks. MAIN = the 7 artefacts with ≥ 5 evaluators.

### `overall.csv` (sheet `Overall`). Values rounded to 2 decimals.

Block 1 (rows 1–8): one row per scope.

| Column | Type | Meaning |
|---|---|---|
| `Scope` | text | `MAIN: 7 projects with >= 5 experts`; `All 10 projects`; `Sensitivity: 7 projects, without EV-08`; `Stage: <stage> (7 projects)`. |
| `N_Tasks` | integer | Artefact × check units in scope. |
| `P1: Agreement` | number 0–1 | Share of checks with the same applicability verdict. |
| `P1: Kappa` | number | Cohen's κ for the two verdicts. Unstable when nearly all checks are applicable. |
| `P1: Both applicable`, `P1: Both N/A`, `P1: Only experts say N/A`, `P1: Only LLM says N/A` | integer | Cells of the 2 × 2 verdict table. |
| `P2: N tasks` | integer | Checks in Part 2. |
| `P2: Expert quality`, `P2: LLM quality` | number 1–5 | Mean quality over Part 2 checks. |
| `P2: Bias (LLM - Expert)` | number | Mean (platform − evaluators). |
| `P2: MAE` | number | Mean \|platform − evaluators\|. |
| `P2: Expert typical MAE` | number | See above. |
| `P2: MAE - Expert typical` | number | Negative = platform closer to the evaluator consensus than a typical evaluator. |
| `P2: Spearman`, `P2: Pearson` | number | Correlation between platform and evaluator quality over Part 2 checks. |
| `P2: LLM within expert range` | number 0–1 | Share of checks where platform quality lies within [min, max] of the evaluators' 1–5 scores. |
| `Secondary: MAE incl 0`, `Secondary: Bias incl 0` | number | Old approach with 0 averaged as a number. Not used for interpretation. |

Block 2 (rows 10–14): 95% percentile bootstrap CIs (5,000 resamples of checks, seed 20261206). Row 11 is the block header. Rows 12–14 = MAIN, All 10, Sensitivity. The cells are **text** such as `82% to 93%` (agreement, in percent) or `-0.35 to -0.00` (other statistics); the columns are P1 Agreement, P2 Bias, P2 MAE, P2 MAE − Expert typical, P2 Spearman. Row 16 holds a note.

### `project_comparison.csv` (sheet `Project Comparison`): one row per artefact (10). The columns are those of `overall.csv` block 1 (rounded to 2 decimals), plus `Project`, `N_Experts` (evaluators) and `Low_N`. `P1: Kappa` is empty where κ is undefined (all checks applicable on both sides).

### `stage_comparison.csv` (sheet `Stage Comparison`): one row per artefact × stage (40). Columns as in `overall.csv` (2 decimals): `Project`, `Stage`, `P1: Agreement`, `P1: Only experts say N/A`, `P1: Only LLM says N/A`, `P2: N tasks`, `P2: Expert quality`, `P2: LLM quality`, `P2: Bias (LLM - Expert)`, `P2: MAE`, `P2: Expert typical MAE`, `Secondary: Bias incl 0`, `Low_N`. P2 columns are empty when `P2: N tasks` = 0.

### `task_comparison.csv` (sheet `Task Comparison`): one row per artefact × check (200). Rounded to 2 decimals.

| Column | Type | Meaning |
|---|---|---|
| `Project`, `Stage`, `Task`, `Subtask` | text | §2 |
| `N_Experts` | integer | Evaluators with a non-blank score. |
| `Expert_Applicable_Share`, `LLM_Applicable_Share` | number 0–1 | §3. |
| `Expert_Applicable`, `LLM_Applicable` | Yes/No | Verdicts (§3). |
| `Applicability_Agree` | Yes/No | Verdicts equal. |
| `Both_Applicable` | Yes/No | Check enters Part 2. |
| `Expert_Quality_Mean`, `Expert_Quality_Median`, `Expert_Quality_Std_Dev`, `Expert_Quality_Conf_Weighted`, `Expert_Quality_Min`, `Expert_Quality_Max` | number 1–5; empty | Evaluator statistics on 1–5 scores (as in `evaluators/project_task_averages.csv`). |
| `LLM_Quality_Mean` | number 1–5; empty | Mean of the per-run artefact scores that are 1–5. |
| `LLM_Quality_Std_Dev_Runs` | number; empty | Sample SD of those scores. |
| `Quality_Diff` | number; empty | `LLM_Quality_Mean − Expert_Quality_Mean`; only for `Both_Applicable` = Yes. |
| `Quality_Abs_Diff` | number; empty | Absolute value of `Quality_Diff`. |
| `Expert_Typical_Quality_Abs_Diff` | number; empty | Typical evaluator absolute gap for this check (see above). |
| `LLM_Within_Expert_Quality_Range` | Yes/No; empty | Platform quality within the evaluators' [min, max]. |
| `Expert_Mean_incl_0`, `LLM_Mean_incl_0`, `LLM_Mean_Files_incl_0`, `Diff_incl_0` | number | Secondary 0-inclusive values (`LLM_Mean_incl_0` uses max over files; `LLM_Mean_Files_incl_0` the mean over files). |
| `Low_N` | Yes; empty | |

### `applicability_disagreements.csv` (sheet `Applicability Disagreements`): one row per check where the verdicts differ (22 rows, all 10 artefacts).

| Column | Type | Meaning |
|---|---|---|
| `Project`, `Stage`, `Task` | text | |
| `N_Experts` | integer | |
| `Expert_Applicable_Share`, `LLM_Applicable_Share` | number 0–1 | |
| `Who_Says_NA` | text | `Experts` or `LLM`: which side judged the check not applicable. |
| `Low_N` | Yes; empty | |

### `sq3_before_after.csv` (sheet `RQ3 Before-After` = SQ3): check-level paired Wilcoxon signed-rank tests, Before vs After. Full precision. Rows 2–37 hold one row per side × outcome × project; the remaining rows are notes.

| Column | Type | Meaning |
|---|---|---|
| `Side` | text | `Experts` or `Platform` (note rows: text). |
| `Outcome` | text | `Quality (1-5, checks applicable in both versions)`: the change in quality mean, using only checks that this side judges applicable in both versions. `Applicability share`: the change in applicability share, all 20 checks. `Mean incl. 0 (secondary)`: the change in the 0-inclusive mean, all 20 checks. |
| `Project` | text | Domain (§2) or `ALL 5 PROJECTS (pooled checks)`. |
| `N_raters_Before`, `N_raters_After` | integer; empty | Evaluators (Experts) or runs (Platform, 5) per version. Empty for pooled rows. |
| `N_check_pairs` | integer | Paired checks. |
| `N_nonzero` | integer | Pairs with a non-zero difference (used by the test). |
| `Mean_Diff (After-Before)`, `Median_Diff` | number | Mean and median of After − Before. |
| `Wilcoxon_W` | number | Wilcoxon statistic (smaller of the signed-rank sums; zero differences dropped). |
| `p_value` | number | Two-sided p. |
| `Rank_biserial_r` | number −1…1 | Matched-pairs rank-biserial effect size (+1 = all checks improve). |
| `Low_N_version` | Yes; empty | One version has fewer than 5 evaluators. |

### `sq3_models.csv` (sheet `RQ3 Models` = SQ3, secondary models). Full precision. The sheet holds **several blocks with different column meanings**; only block 1 matches the header row.

1. Rows 2–4, under the header in row 1 (`Outcome`, `Model`, `N_ratings`, `N_evaluators`, `After_effect (coef; OR for GEE)`, `SE (log-odds for GEE)`, `z`, `p_value`, `CI95_low`, `CI95_high`). Linear mixed models (quality 1–5; score incl. 0) and a GEE logistic model (applicability), each with fixed effects After + project + check. The linear models have a random intercept per evaluator; the GEE uses an exchangeable correlation within evaluator. The effect is in score points (linear) or an odds ratio (GEE).
2. Between-subjects rating-level Mann-Whitney U per project (title row, then header row): `Project`, `N ratings Before`, `N ratings After`, `Mean quality Before`, `Mean quality After`, `U`, `p_value`. Secondary: ratings from the same evaluator are not independent.
3. Within-subject rater EV-36, who scored both versions of every project (title row, then header row): `Evaluator`, `Project`, `N pairs quality (both 1-5)`, `Mean diff quality`, `W`, `p_value`, `N pairs incl. 0`, `Mean diff incl. 0`, `W`, `p_value`. Then a text row with applicability transitions.
4. Platform run level (title row, then header row): `Project`, `Mean quality Before`, `SD Before`, `Mean quality After`, `SD After`, `Diff`, `U`, `p_value`, `Mean applicable checks Before`, `Mean applicable checks After`. Exact Mann-Whitney test, 5 vs 5 runs. Per-run artefact quality = mean of the run's 1–5 check scores (max over files).
5. A note row.

### `sq3_concordance.csv` (sheet `RQ3 Concordance` = SQ3 concordance): rows 2–7 hold the 5 projects plus the pooled row. Full precision. Rows 8–10 are notes, including the pooled Spearman bootstrap CI (0.37 to 0.75).

| Column | Type | Meaning |
|---|---|---|
| `Project` | text | Domain or `ALL 5 PROJECTS (pooled checks)`. |
| `N checks (applicable both versions, both sides)` | integer | Checks that both evaluators and platform judge applicable in both versions. |
| `Expert mean change (quality)`, `Platform mean change (quality)` | number | Mean After − Before quality change over those checks. |
| `Same direction (quality)` | Yes/No | The two mean changes have the same sign. |
| `Sign agreement (checks where both changed)` | number 0–1 | Among checks where both sides' change is non-zero, the share with the same sign. |
| `Spearman (expert vs platform change)` | number | Spearman correlation of the per-check changes. |
| `Expert mean change (applicability share)`, `Platform mean change (applicability share)` | number | Mean change in applicability share, all 20 checks. |
| `Same direction (applicability)` | Yes/No; empty | |
| `Low_N_version` | Yes; empty | |

### `sq4_consistency.csv` (sheet `RQ4 Consistency` = SQ4): rows 2–17 hold one row per scope. Full precision. Rows 18–21 are notes.

| Column | Type | Meaning |
|---|---|---|
| `Scope` | text | `MAIN: 7 artefacts with >= 5 experts`, `All 10 artefacts`, `Stage: <stage> (7 artefacts)`, `<Domain> - Before` / `<Domain> - After` (with `(low N)` where < 5 evaluators). |
| `N checks (both SDs defined)` | integer | Checks both sides judge applicable, with ≥ 2 1–5 scores on each side. |
| `Mean platform run-to-run SD` | number | Mean of the sample SD of the platform's per-run 1–5 scores. |
| `Mean between-expert SD` | number | Mean of the sample SD of the evaluators' 1–5 scores. |
| `RMS ratio (platform / expert)` | number | √(mean platform variance / mean evaluator variance). < 1 = the platform varies less between its runs than evaluators vary between each other. |
| `Share of checks: platform SD < expert SD` | number 0–1 | |
| `Share of checks: platform SD = 0` | number 0–1 | |
| `Wilcoxon p (platform SD vs expert SD)` | number | Paired Wilcoxon signed-rank test, two-sided. |
| `Applicability consistency: platform (share of runs with majority verdict)` | number 0–1 | Per check, max(applicable runs, non-applicable runs) / 5, averaged over all checks in scope. |
| `Applicability consistency: experts (share with majority verdict)` | number 0–1 | Per check, max(share, 1 − share), averaged. |

### `confidence_subgroups.csv` (sheet `Confidence Subgroups`): rows 2–4 (MAIN scope, exploratory). Full precision. Rows 5–7 are notes.

| Column | Type | Meaning |
|---|---|---|
| `Expert ratings used` | text | `All ratings`, `Confidence >= 4`, `Confidence <= 3`. Evaluator verdicts and quality are recomputed from these ratings only; platform values are unchanged. |
| `N checks` | integer | MAIN-scope checks with at least one rating in the subgroup (verified: 140 / 140 / 105). |
| `P1: Agreement`, `P2: N checks`, `P2: Expert quality`, `P2: Platform quality`, `P2: Bias (platform - expert)`, `P2: MAE`, `P2: Expert typical MAE`, `P2: MAE - Expert typical`, `P2: Spearman` | | As in `overall.csv`. |
| `N ratings` | integer | Number of ratings in the subgroup counted over **all 10 artefacts** (1,538 = all non-blank ratings; 1,258 + 278 = 1,536 because 2 ratings have no confidence). The MAIN scope used for the other columns contains 1,358 ratings (1,149 with confidence ≥ 4, 207 with confidence ≤ 3). This is documented here as found; the value is unchanged. |

### `expertise_moderator.csv` (sheet `Expertise Moderator`): rows 2–7 (exploratory). Unit = evaluator. Full precision. Rows 8–10 are notes.

| Column | Type | Meaning |
|---|---|---|
| `Profile variable` | text | `Ethics familiarity`, `MLOps familiarity`, `Years of ML/AI experience`. |
| `Split` | text | High vs low threshold (`>= 4 vs < 4`; `>= 3 vs < 3` years). |
| `Agreement measure` | text | `Quality MAE vs platform`: mean \|evaluator 1–5 score − platform quality\| on checks the platform judges applicable. `Applicability agreement with platform`: share of the evaluator's checks where their verdict matches the platform's. |
| `N high`, `Mean high`, `N low`, `Mean low` | | Group sizes and means. |
| `Mann-Whitney p (high vs low)` | number | |
| `N known` | integer | Evaluators with this profile value. |
| `Spearman rho (variable vs measure)`, `Spearman p` | number | Correlation with the profile variable as reported. For years of experience this used the exact years, which are not released (see `CHANGES-ANONYMISATION.md`). |
| `N profile missing` | integer | Evaluators without this profile value. |

### `pooled_checks.csv` (sheet `Pooled Checks`): rows 2–21 hold one row per check, pooled over all 10 artefacts and both versions (descriptive), sorted by evaluator quality. Full precision. Rows 22–23 are notes.

| Column | Type | Meaning |
|---|---|---|
| `Stage`, `Check` | text | Stage and task name. |
| `Expert ratings` | integer | Non-blank evaluator scores. |
| `Expert: share applicable`, `Expert: quality (1-5)`, `Expert: mean incl. 0` | number | Pooled over ratings. |
| `Platform runs (10 artefacts x 5)` | integer | 50. |
| `Platform: share applicable`, `Platform: quality (1-5)`, `Platform: mean incl. 0` | number | Pooled over runs (artefact score = max over files). |

### `notes.csv` (sheet `Notes`): `Item`, `Detail`. The analyst's explanation of the comparison workbook.

---

## 10. `data/sheet_index.csv`

| Column | Type | Meaning |
|---|---|---|
| `csv_file` | text | Path of the CSV relative to the repository root. |
| `source_workbook` | text | File in `original_spreadsheets/`. |
| `source_sheet` | text | Sheet name in that workbook. |
| `rows`, `columns` | integer | Used range of the sheet (= rows and columns of the CSV, header included). |

## 11. Files written by `analysis/reproduce.py` (`analysis/output/`, not committed)

These recomputed tables follow the definitions above and use the column names given in the script's docstring. `reproduced_values.json` is a flat `{key: value}` dictionary, unrounded. `reproduction_report.md` is written by `check_against_paper.py`.
