# Can an LLM Judge AI Ethics Compliance? An Empirical Validation Against Human Expert Assessment

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25195409.svg)](https://doi.org/10.5281/zenodo.25195409)

Guilherme Palumbo¹ ([ORCID](https://orcid.org/0000-0001-6633-3033)), Davide Carneiro² ([ORCID](https://orcid.org/0000-0002-6650-0388)), Victor Alves³ ([ORCID](https://orcid.org/0000-0003-1819-7051))

¹ CIICESI, ESTG, Instituto Politécnico do Porto, Felgueiras, Portugal
² INESC TEC: Instituto de Engenharia de Sistemas e Computadores, Tecnologia e Ciência, Porto, Portugal
³ ALGORITMI Research Centre / LASI, University of Minho, Braga, Portugal

Corresponding author: Guilherme Palumbo (gfp@estg.ipp.pt)

Data, materials and reproducibility package for the article *Can an LLM Judge AI Ethics Compliance? An Empirical Validation Against Human Expert Assessment*.

This repository holds the research data behind the validation of **EthicAI**, an LLM-based platform that scores machine-learning codebases against 20 ethics-related compliance checks. The platform's scores are compared with those of 38 blinded human evaluators. The repository contains the raw scores of both sides, the analysis tables as published, the evaluated code, the evaluation materials, and scripts that recompute the reported statistics from the raw data and check them against the published values.

The methodology and the task/check catalogue are described in the companion repository **[code-analysis-metrics](https://github.com/guilhermefragapalumbo/code-analysis-metrics)**.

## How to cite

Please cite the article and this dataset. Machine-readable metadata is in [`CITATION.cff`](CITATION.cff); GitHub shows it under *Cite this repository*. The dataset is archived on Zenodo: [10.5281/zenodo.25195409](https://doi.org/10.5281/zenodo.25195409) (all versions; v1.0.0: [10.5281/zenodo.25195410](https://doi.org/10.5281/zenodo.25195410)).

> Palumbo, G., Carneiro, D., & Alves, V. (2026). *Can an LLM Judge AI Ethics Compliance? An Empirical Validation Against Human Expert Assessment: data and reproducibility package* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25195409

## Study design in short

| | |
|---|---|
| Checks | 20 compliance checks, 5 in each of 4 lifecycle stages: Data Ingestion, Data Preprocessing, Model Training & Tuning, Model Evaluation (`materials/compliance_checks.md`). |
| Artefacts | 5 Python ML projects (Agriculture, Entertainment, Autonomous Driving/Safety, Industrial IoT, Education), each in a **Before** (version A) and an **After** (version B) version: 10 artefacts in total. |
| Platform | EthicAI scanned each artefact **5 times** with **GPT-5.5**. It scores each file; the artefact score per run is the **maximum over its files**. |
| Evaluators | 38 evaluator IDs, blinded to the project names, the version history and the platform's scores. They contributed **77 artefact evaluations** from **44 workbooks**. Each workbook held two artefacts (`E1`–`E5`), and 8 submissions came from teams. Evaluators also gave a 1–5 confidence for every score. |
| Main scope | **MAIN** = the 7 artefacts with ≥ 5 evaluators (140 artefact × check units). All 10 artefacts are also reported. |
| Questions | SQ1: agreement between platform and evaluators. SQ3: do both register the Before → After change? SQ4: is the platform more consistent across runs than evaluators are with each other? (The spreadsheets label SQ3 and SQ4 as RQ3 and RQ4.) |

### How 0 is treated (two-part approach)

In the rubric, **0 means *not applicable***, and **1–5 is a quality scale** (1 = applicable but absent … 5 = fully implemented). Because 0 is a category and not a quality level below 1, it is never averaged with 1–5. Every analysis has two parts:

1. **Part 1, applicability (0 vs 1–5).** A check is applicable for the evaluators if ≥ 50% of them scored it 1–5. For the platform, it is applicable if the artefact score is 1–5 in ≥ 3 of 5 runs. The two verdicts are compared (agreement, Cohen's κ).
2. **Part 2, quality (1–5 only).** Only checks that **both** sides judge applicable enter Part 2. Evaluator quality is the mean of the 1–5 scores; platform quality is the mean of the per-run 1–5 scores. Reported statistics: bias, MAE, a typical-evaluator MAE baseline and Spearman correlation.

Means that count 0 as a number are kept in the spreadsheets as clearly labelled *secondary* columns, for transparency only.

## Repository contents

```
README.md                    this file
CHANGES-ANONYMISATION.md     every change made to protect evaluators' identities
CITATION.cff, .zenodo.json   citation and archiving metadata
LICENSE-DATA                 CC BY 4.0 (data, documentation, materials)
LICENSE-CODE                 MIT (analysis/ and artefacts/)
checksums.sha256             SHA-256 of every file (verify with: sha256sum -c checksums.sha256)
data/
  raw/platform_scores.csv    platform: 10 artefacts x 5 runs x 20 checks, one score per file
  raw/evaluator_scores.csv   evaluators: 77 evaluations x 20 checks, score + confidence + banded profile
  evaluators_profile.csv     one row per evaluator ID (anonymised)
  derived/platform/          every other sheet of the scan workbook (7 files)
  derived/evaluators/        every other sheet of the evaluator workbook (8 files)
  derived/comparison/        every sheet of the comparison workbook (13 files)
  sheet_index.csv            CSV file -> source workbook and sheet
  codebook.md                every column of every CSV: type, scale, allowed values, meaning
original_spreadsheets/       the three analysis workbooks (one anonymised copy, see below)
materials/
  rubric.md                  0-5 scoring rubric and instructions, verbatim
  confidence_scale.md        1-5 confidence scale, verbatim
  profile_form.md            evaluator profile form (fields and guidance), verbatim
  compliance_checks.md       the 20 checks with their full descriptions, verbatim
  evaluator_workbooks/       the 5 blank workbooks E1-E5 as distributed
artefacts/                   the 10 evaluated code versions (24 Python files), unchanged
analysis/
  requirements.txt           pinned package versions
  export_csv.py              rebuilds data/ from original_spreadsheets/ (or checks it with --check)
  reproduce.py               recomputes the analysis from data/raw/ only
  check_against_paper.py     compares the recomputed values with expected_values.json
  expected_values.json       574 published values (paper and spreadsheets)
```

### Data files

- **`data/raw/`** holds the two inputs from which the analysis is recomputed. Each is an unchanged export of the `Scores` sheet of its workbook (except the anonymised experience column in `evaluator_scores.csv`).
- **`data/derived/`** holds every other analysis sheet of the three workbooks, one CSV per sheet, exported exactly as stored. Sheets that contain several tables or explanatory notes are exported with that layout; `codebook.md` describes each block.
- Exports follow these rules: UTF-8, `.` as decimal separator, empty cells left empty. Values are written exactly as stored in the `.xlsx` (no re-rounding; integers as integers, decimals in full). Several sheets store statistics already rounded to 2 decimals; the codebook says which. `python analysis/export_csv.py --check` confirms that every CSV still equals its sheet.

### Original spreadsheets

| File | Status |
|---|---|
| `EthicAI_Scan_Results_10projects_5runs.xlsx` | Unchanged (byte-identical). |
| `LLM_vs_Expert_Comparison.xlsx` | Unchanged (byte-identical). |
| `Expert_Evaluation_Analysis_anonymised.xlsx` | Copy of `Expert_Evaluation_Analysis.xlsx` with the free-text profile columns grouped or removed. All other cells are unchanged. See below. |

### Artefacts

Folder names match the `Project` column in the data. Version **A = Before**, version **B = After**.

| Folder in `artefacts/` | Domain | Version | Workbook | Files | Evaluators |
|---|---|---|---|---:|---:|
| `Sample1_Crop_Yield_Prediction_A` | Agriculture | Before | E1 | 1 | 9 |
| `Sample2_Crop_Yield_Prediction_B` | Agriculture | After | E5 | 1 | 15 |
| `Sample1_Movie_Recommendation_System_A` | Entertainment | Before | E2 | 3 | 4 (low N) |
| `Sample2_Movie_Recommendation_System_B` | Entertainment | After | E1 | 3 | 8 |
| `Sample1_Pedestrian_Detection_Safety_System_A` | Autonomous Driving/Safety | Before | E3 | 4 | 6 |
| `Sample2_Pedestrian_Detection_Safety_System_B` | Autonomous Driving/Safety | After | E2 | 4 | 2 (low N) |
| `Sample1_Predictive_Maintenance_A` | Industrial IoT | Before | E4 | 3 | 7 |
| `Sample2_Predictive_Maintenance_B` | Industrial IoT | After | E3 | 3 | 6 |
| `Sample1_Student_Grade_Prediction_A` | Education | Before | E5 | 1 | 17 |
| `Sample2_Student_Grade_Prediction_B` | Education | After | E4 | 1 | 3 (low N) |

The artefacts are published exactly as the evaluators received them and as the platform scanned them, with Windows (CRLF) line endings. They are study stimuli, not working software, and are not meant to run. The two Crop Yield `pipeline.py` files contain a syntax error (an `if` statement without a body), and `Sample2_Pedestrian_Detection_Safety_System_B/evaluate.py` uses an undefined variable (`start_time`). These were deliberately left unchanged.

## Anonymisation

Evaluators are identified only by arbitrary IDs (`EV-01` … `EV-38`). Because the panel is small, the free-text profile fields were changed before publication. **Role** was grouped into *Researcher/academic*, *Student*, *Industry practitioner* or *Not reported*. **Specialisation** was removed. **Years of experience** was banded into `<1`, `1-2`, `3-5`, `>5`. These changes apply to `data/evaluators_profile.csv`, `data/raw/evaluator_scores.csv` and the anonymised workbook copy. The original free-text values do not appear anywhere in this repository. The repository contains no names, e-mail addresses, institutions or dates of birth; this was checked in every sheet, including the Notes sheets, and in the file metadata. The completed evaluator workbooks are not published. Details, counts and the remaining re-identification risk: [`CHANGES-ANONYMISATION.md`](CHANGES-ANONYMISATION.md).

## How to reproduce

Requirements: Python 3.13 (tested) and the pinned packages.

```bash
git clone https://github.com/guilhermefragapalumbo/ethicai-validation-study.git
cd ethicai-validation-study
sha256sum -c checksums.sha256               # optional: verify file integrity
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r analysis/requirements.txt
python analysis/export_csv.py --check       # data/ equals the spreadsheets
python analysis/reproduce.py                # recompute from data/raw/ -> analysis/output/
python analysis/check_against_paper.py      # compare with expected_values.json -> analysis/output/reproduction_report.md
```

`reproduce.py` uses only `data/raw/` (and `data/evaluators_profile.csv` for the count of team submissions). It recomputes:

- the number of evaluators per artefact;
- Krippendorff's α per artefact: applicability (nominal) and quality (ordinal and interval, 1–5), plus ordinal quality α per stage;
- SQ1 Part 1 (agreement, Cohen's κ) and Part 2 (bias, MAE, typical evaluator MAE, Spearman, Pearson). These are computed for MAIN, all 10 artefacts, MAIN without EV-08 (sensitivity), and per stage. MAIN, all 10 and the sensitivity scope also get 95% percentile bootstrap CIs (5,000 resamples of checks, seed 20261206);
- SQ3: paired Wilcoxon tests Before vs After, per project and pooled, for evaluators and platform (quality, applicability share, mean incl. 0);
- SQ3 concordance: pooled sign agreement and Spearman, with a bootstrap CI;
- SQ4: platform run-to-run SD vs between-evaluator SD (RMS ratio, shares, Wilcoxon test, applicability consistency), per scope and per artefact.

The definitions in `reproduce.py` follow the Notes sheets of the workbooks.

### Reproduction result

`check_against_paper.py` compares 574 published values: the 19 key values of the article plus every value of the corresponding spreadsheet tables. A rounded value matches only if the reproduced value, formatted to the same decimals, gives the same text, sign included. Spreadsheet values stored in full precision must agree to within 1e-9. Nothing in the data was adjusted to obtain agreement.

| Group | Values | Match |
|---|---:|---:|
| Article (MAIN N = 112, bias −0.17, MAE 0.67, typical evaluator MAE 0.74, Spearman 0.80, applicability agreement 0.88, concordance sign agreement 0.81 and Spearman 0.585 [0.37, 0.75], SQ4 RMS ratio 0.43, counts) | 19 | 19 |
| SQ1 overall table (all scopes and columns) | 119 | 119 |
| Krippendorff's α (10 artefacts × 3) | 30 | 30 |
| Evaluators per artefact | 10 | 10 |
| SQ3 Wilcoxon tests (36 rows × 5 values) | 180 | 180 |
| SQ3 concordance | 42 | 42 |
| SQ4 consistency (16 scopes × 9 values) | 144 | 144 |
| SQ1 bootstrap CIs (3 scopes × 5 statistics × 2 bounds) | 30 | 24 |

**The 6 values that do not reproduce** are all bootstrap CI bounds of the Part 2 bias and MAE. Each differs by 0.01:

| Scope | Statistic | Published | Reproduced |
|---|---|---|---|
| MAIN | bias, upper | −0.00 | 0.00 (+0.005) |
| MAIN | MAE, upper | 0.81 | 0.80 |
| All 10 | bias, lower | −0.30 | −0.31 |
| All 10 | bias, upper | −0.03 | −0.02 |
| MAIN without EV-08 | bias, upper | −0.01 | 0.00 (+0.004) |
| MAIN without EV-08 | MAE, upper | 0.81 | 0.80 |

The data and the point estimates reproduce exactly. The other 24 CI bounds, and the concordance CI, match. The differences come from the bootstrap's random-number stream: the original script's exact resampling procedure is not recorded, and `reproduce.py` uses `numpy.random.default_rng(20261206)` with joint resampling of checks. Across 30 different seeds, the upper bound of the MAIN bias CI ranged from −0.003 to +0.013 and was ≥ 0 in 26 of 30 runs. The MAIN bias CI should therefore be read as **touching zero**, not as clearly excluding it.

One numerical detail: in SQ4, standard deviations are rounded to 12 decimals before they are compared. This makes mathematically equal SDs (e.g. 1/√3 on both sides) count as ties. Without it, three SQ4 values of low-N artefacts differ in the 3rd–4th decimal. The rule is documented in `reproduce.py`.

## Known limitations

- **Moderate inter-evaluator reliability.** Krippendorff's α for quality (ordinal, 1–5) ranges from 0.21 to 0.70 across artefacts. α for applicability ranges from 0.00 to 0.65. The evaluator mean is a noisy reference, which is why the platform is compared with a *typical evaluator* baseline.
- **Low-N versions.** Three versions have fewer than 5 evaluators: Entertainment Before (4), Autonomous Driving After (2) and Education After (3). They are excluded from the MAIN scope and flagged `Low_N`. Before/After comparisons involving them (SQ3, and SQ4 per artefact) rest on few raters.
- **Team submissions.** 8 evaluator IDs are teams (2–4 people) and count as one evaluator each.
- **Single LLM and prompt.** All platform scores come from one model (GPT-5.5) with one scanning prompt, in 5 runs. Results may not carry over to other models or prompts. The scanning prompt is not included in this version of the repository.
- **Dependence between checks.** Bootstrap CIs resample checks, which are not fully independent within an artefact, so the intervals are approximate and somewhat narrow. See also the CI reproduction note above.
- **Profiles.** Profiles are self-reported and 14 of 38 are empty or have no role. Subgroup and expertise analyses are exploratory. The Spearman correlation with years of experience (`Expertise Moderator`) cannot be recomputed from the banded data.
- **Synthetic code.** The artefacts are small synthetic projects written for the study (1–4 files each), not production systems.

## Licence

- Data, documentation and materials (`data/`, `original_spreadsheets/`, `materials/`, Markdown files): **CC BY 4.0**, see [`LICENSE-DATA`](LICENSE-DATA).
- Code (`analysis/`, `artefacts/`): **MIT**, see [`LICENSE-CODE`](LICENSE-CODE).
