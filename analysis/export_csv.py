"""Export every sheet of the spreadsheets in original_spreadsheets/ to CSV.

Values are written exactly as stored in the .xlsx cells:
  * integers as integers, floating-point numbers with Python's shortest
    round-trip representation (repr), so no value is rounded or reformatted;
  * text unchanged; empty cells as empty fields;
  * UTF-8, comma-separated, '.' as decimal separator, '\n' line endings.
The sheet's used range (A1 to the last used row/column) is exported as is,
including blank separator rows and the explanatory text rows that some
sheets carry below their tables.

Usage (from the repository root):
    python analysis/export_csv.py            # (re)write data/
    python analysis/export_csv.py --check    # verify data/ matches the spreadsheets
"""
import csv
import io
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SS = ROOT / "original_spreadsheets"

SCAN = "EthicAI_Scan_Results_10projects_5runs.xlsx"
EXPERT = "Expert_Evaluation_Analysis_anonymised.xlsx"
COMP = "LLM_vs_Expert_Comparison.xlsx"

# (workbook, sheet) -> CSV path relative to the repository root
SHEETS = {
    (SCAN, "Scores"): "data/raw/platform_scores.csv",
    (SCAN, "Project Task Averages"): "data/derived/platform/project_task_averages.csv",
    (SCAN, "Project Stage Averages"): "data/derived/platform/project_stage_averages.csv",
    (SCAN, "Two-Part Task"): "data/derived/platform/two_part_task.csv",
    (SCAN, "Two-Part Stage"): "data/derived/platform/two_part_stage.csv",
    (SCAN, "Two-Part Project"): "data/derived/platform/two_part_project.csv",
    (SCAN, "Notes"): "data/derived/platform/notes.csv",
    (EXPERT, "Scores"): "data/raw/evaluator_scores.csv",
    (EXPERT, "Project Task Averages"): "data/derived/evaluators/project_task_averages.csv",
    (EXPERT, "Project Stage Averages"): "data/derived/evaluators/project_stage_averages.csv",
    (EXPERT, "Project Summary"): "data/derived/evaluators/project_summary.csv",
    (EXPERT, "Agreement"): "data/derived/evaluators/agreement.csv",
    (EXPERT, "Evaluator Consistency"): "data/derived/evaluators/evaluator_consistency.csv",
    (EXPERT, "Leave-One-Out"): "data/derived/evaluators/leave_one_out.csv",
    (EXPERT, "Evaluators"): "data/evaluators_profile.csv",
    (EXPERT, "Eval Columns"): "data/derived/evaluators/eval_columns.csv",
    (EXPERT, "Notes"): "data/derived/evaluators/notes.csv",
    (COMP, "Overall"): "data/derived/comparison/overall.csv",
    (COMP, "Project Comparison"): "data/derived/comparison/project_comparison.csv",
    (COMP, "Stage Comparison"): "data/derived/comparison/stage_comparison.csv",
    (COMP, "Task Comparison"): "data/derived/comparison/task_comparison.csv",
    (COMP, "Applicability Disagreements"): "data/derived/comparison/applicability_disagreements.csv",
    (COMP, "RQ3 Before-After"): "data/derived/comparison/sq3_before_after.csv",
    (COMP, "RQ3 Models"): "data/derived/comparison/sq3_models.csv",
    (COMP, "RQ3 Concordance"): "data/derived/comparison/sq3_concordance.csv",
    (COMP, "RQ4 Consistency"): "data/derived/comparison/sq4_consistency.csv",
    (COMP, "Confidence Subgroups"): "data/derived/comparison/confidence_subgroups.csv",
    (COMP, "Expertise Moderator"): "data/derived/comparison/expertise_moderator.csv",
    (COMP, "Pooled Checks"): "data/derived/comparison/pooled_checks.csv",
    (COMP, "Notes"): "data/derived/comparison/notes.csv",
}


def cell_text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        raise TypeError("boolean cell found; not expected in these workbooks")
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, str):
        return v
    raise TypeError(f"unexpected cell type {type(v).__name__}: {v!r}")


def sheet_csv(ws):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row,
                            min_col=1, max_col=ws.max_column, values_only=True):
        w.writerow([cell_text(v) for v in row])
    return buf.getvalue()


def main(check=False):
    books = {}
    for wbname in {k[0] for k in SHEETS}:
        books[wbname] = openpyxl.load_workbook(SS / wbname)
    # every sheet must be mapped, so that nothing is silently left out
    for wbname, wb in books.items():
        for s in wb.sheetnames:
            assert (wbname, s) in SHEETS, f"sheet not mapped: {wbname} / {s}"
    index = io.StringIO()
    iw = csv.writer(index, lineterminator="\n")
    iw.writerow(["csv_file", "source_workbook", "source_sheet", "rows", "columns"])
    bad = 0
    for (wbname, s), rel in SHEETS.items():
        ws = books[wbname][s]
        text = sheet_csv(ws)
        iw.writerow([rel, wbname, s, ws.max_row, ws.max_column])
        p = ROOT / rel
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                print(f"MISMATCH {rel}")
                bad += 1
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8", newline="")
    ip = ROOT / "data" / "sheet_index.csv"
    if check:
        if ip.read_text(encoding="utf-8") != index.getvalue():
            print("MISMATCH data/sheet_index.csv"); bad += 1
        print("OK: all CSV files match the spreadsheets" if not bad else f"{bad} mismatches")
        return 1 if bad else 0
    ip.write_text(index.getvalue(), encoding="utf-8", newline="")
    print(f"Wrote {len(SHEETS)} CSV files and data/sheet_index.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv))
