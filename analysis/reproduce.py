"""Recompute the study's analysis tables from the raw data in data/raw/.

Inputs (only):
    data/raw/platform_scores.csv   EthicAI platform: 10 artefacts x 5 runs x 20 checks, one score per file
    data/raw/evaluator_scores.csv  Human evaluators: one row per evaluator x artefact x check
    data/evaluators_profile.csv    used only for the number of team submissions

Outputs (written to analysis/output/):
    check_table.csv          per artefact x check: applicability and quality, both sides
    evaluators_per_artefact.csv
    agreement_alpha.csv      Krippendorff's alpha per artefact (and per stage)
    sq1_overall.csv          SQ1 Part 1 / Part 2 by scope, with bootstrap CIs
    sq1_per_artefact.csv
    sq3_before_after.csv     paired Wilcoxon, Before vs After, per project and pooled, both sides
    sq3_concordance.csv
    sq4_consistency.csv
    reproduced_values.json   flat dictionary of the values checked by check_against_paper.py

Definitions follow the Notes sheets of the original spreadsheets:
  * Score 0 = not applicable; 1-5 = quality. Two parts: applicability (0 vs 1-5) and quality (1-5 only).
  * Platform artefact score per run = MAXIMUM over the artefact's files.
    Platform check applicable if the artefact score is 1-5 in >= 3 of 5 runs;
    platform quality = mean of the per-run scores that are 1-5.
  * Evaluator check applicable if >= 50% of evaluators scored it 1-5;
    evaluator quality = mean of the 1-5 scores. Blank scores are excluded.
  * Typical evaluator MAE: per check, for each evaluator with a 1-5 score, |score - mean of the
    other evaluators' 1-5 scores|, averaged over evaluators; then averaged over checks.
  * MAIN scope = the 7 artefacts with >= 5 evaluators.
  * Bootstrap: percentile, 5,000 resamples of checks, numpy.random.default_rng(20261206), a fresh
    generator per scope; each resample draws checks from the scope and recomputes Part 1 and Part 2.
  * Version A = Before, version B = After.
  * SQ4: before SDs are compared (share platform SD < evaluator SD, Wilcoxon test) they are rounded
    to 12 decimals, so that mathematically equal SDs computed in floating point (e.g. 1/sqrt(3) on
    both sides) count as ties and equal |differences| get equal ranks. The means and the RMS
    ratio use the unrounded SDs. Without this step, 3 SQ4 values of low-N artefacts change in the
    3rd-4th decimal (All 10 share, Education After share and p, Autonomous Driving After p).

Usage (from the repository root):  python analysis/reproduce.py
"""
import json
import warnings
from pathlib import Path

import krippendorff
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, rankdata, spearmanr, wilcoxon

warnings.filterwarnings("ignore", category=RuntimeWarning)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "analysis" / "output"
SEED = 20261206
N_BOOT = 5000
KEY = ["Project", "Stage", "Task"]
STAGES = ["Data Ingestion", "Data Preprocessing", "Model Training & Tuning", "Model Evaluation"]
DOMAIN = {
    "Crop_Yield_Prediction": "Agriculture",
    "Movie_Recommendation_System": "Entertainment",
    "Pedestrian_Detection_Safety_System": "Autonomous Driving/Safety",
    "Predictive_Maintenance": "Industrial IoT",
    "Student_Grade_Prediction": "Education",
}
SD_DECIMALS = 12


def domain_of(project):
    core = project.split("_", 1)[1].rsplit("_", 1)[0]
    return DOMAIN[core]


def version_of(project):
    return "Before" if project.endswith("_A") else "After"


# ---------------------------------------------------------------- loading
def load():
    pl = pd.read_csv(RAW / "platform_scores.csv")
    ev = pd.read_csv(RAW / "evaluator_scores.csv")
    prof = pd.read_csv(ROOT / "data" / "evaluators_profile.csv")
    files = [c for c in pl.columns if c.startswith("ScoreFile")]
    pl["Artefact_Score"] = pl[files].max(axis=1, skipna=True)
    assert pl["Artefact_Score"].notna().all()
    return pl, ev, prof


# ---------------------------------------------------------------- per-check table
def platform_checks(pl):
    def f(g):
        s = g["Artefact_Score"]
        q = s[s >= 1]
        n_app = int((s >= 1).sum())
        return pd.Series({
            "Platform_Runs": len(s),
            "Platform_Applicable_Runs": n_app,
            "Platform_Applicable_Share": n_app / len(s),
            "Platform_Applicable": n_app >= 3,
            "Platform_Quality": q.mean() if len(q) else np.nan,
            "Platform_Quality_SD_Runs": q.std(ddof=1) if len(q) > 1 else np.nan,
            "Platform_Mean_incl_0": s.mean(),
            "Platform_Applicability_Consistency": max(n_app, len(s) - n_app) / len(s),
        })
    return pl.groupby(KEY).apply(f, include_groups=False).reset_index()


def evaluator_checks(ev):
    e = ev[ev["Score"].notna()]

    def f(g):
        s = g["Score"]
        q = s[s >= 1]
        share = (s >= 1).mean()
        typ = []
        qv = q.values
        for i in range(len(qv)):
            others = np.delete(qv, i)
            if len(others):
                typ.append(abs(qv[i] - others.mean()))
        return pd.Series({
            "Evaluator_N": len(s),
            "Evaluator_Applicable_Share": share,
            "Evaluator_Applicable": share >= 0.5,
            "Evaluator_Quality": q.mean() if len(q) else np.nan,
            "Evaluator_Quality_SD": q.std(ddof=1) if len(q) > 1 else np.nan,
            "Evaluator_Quality_Min": q.min() if len(q) else np.nan,
            "Evaluator_Quality_Max": q.max() if len(q) else np.nan,
            "Evaluator_Mean_incl_0": s.mean(),
            "Evaluator_Typical_Abs_Diff": np.mean(typ) if typ else np.nan,
            "Evaluator_Applicability_Consistency": max(share, 1 - share),
        })
    return e.groupby(KEY).apply(f, include_groups=False).reset_index()


def check_table(pl, ev):
    t = evaluator_checks(ev).merge(platform_checks(pl), on=KEY, how="outer", validate="1:1")
    assert len(t) == 200 and t.notna()["Evaluator_N"].all()
    t["Platform_Applicable"] = t["Platform_Applicable"].astype(bool)
    t["Evaluator_Applicable"] = t["Evaluator_Applicable"].astype(bool)
    t["Domain"] = t["Project"].map(domain_of)
    t["Version"] = t["Project"].map(version_of)
    return t


# ---------------------------------------------------------------- statistics helpers
def kappa(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return np.nan if np.isclose(pe, 1) else (po - pe) / (1 - pe)


def fast_spearman(x, y):
    if len(x) < 2:
        return np.nan
    rx, ry = rankdata(x), rankdata(y)
    if rx.std() == 0 or ry.std() == 0:
        return np.nan
    return np.corrcoef(rx, ry)[0, 1]


def sq1(t):
    """Part 1 and Part 2 on a set of checks."""
    ea, pa = t["Evaluator_Applicable"].values, t["Platform_Applicable"].values
    both = t[ea & pa]
    d = both["Platform_Quality"] - both["Evaluator_Quality"]
    within = ((both["Platform_Quality"] >= both["Evaluator_Quality_Min"])
              & (both["Platform_Quality"] <= both["Evaluator_Quality_Max"]))
    return {
        "N_checks": len(t),
        "P1_agreement": (ea == pa).mean(),
        "P1_kappa": kappa(ea, pa),
        "P1_both_applicable": int((ea & pa).sum()),
        "P1_both_NA": int((~ea & ~pa).sum()),
        "P1_only_evaluators_NA": int((~ea & pa).sum()),
        "P1_only_platform_NA": int((ea & ~pa).sum()),
        "P2_N": len(both),
        "P2_evaluator_quality": both["Evaluator_Quality"].mean(),
        "P2_platform_quality": both["Platform_Quality"].mean(),
        "P2_bias": d.mean(),
        "P2_MAE": d.abs().mean(),
        "P2_typical_evaluator_MAE": both["Evaluator_Typical_Abs_Diff"].mean(),
        "P2_MAE_minus_typical": d.abs().mean() - both["Evaluator_Typical_Abs_Diff"].mean(),
        "P2_spearman": spearmanr(both["Evaluator_Quality"], both["Platform_Quality"])[0] if len(both) > 1 else np.nan,
        "P2_pearson": pearsonr(both["Evaluator_Quality"], both["Platform_Quality"])[0] if len(both) > 1 else np.nan,
        "P2_within_evaluator_range": within.mean() if len(both) else np.nan,
    }


def sq1_bootstrap(t):
    rng = np.random.default_rng(SEED)
    ea = t["Evaluator_Applicable"].values
    pa = t["Platform_Applicable"].values
    eq = t["Evaluator_Quality"].values
    pq = t["Platform_Quality"].values
    ty = t["Evaluator_Typical_Abs_Diff"].values
    n = len(t)
    res = np.empty((N_BOOT, 5))
    for b in range(N_BOOT):
        ix = rng.integers(0, n, n)
        m = ea[ix] & pa[ix]
        d = pq[ix][m] - eq[ix][m]
        res[b] = [(ea[ix] == pa[ix]).mean(), d.mean(), np.abs(d).mean(),
                  np.abs(d).mean() - ty[ix][m].mean(), fast_spearman(eq[ix][m], pq[ix][m])]
    names = ["P1_agreement", "P2_bias", "P2_MAE", "P2_MAE_minus_typical", "P2_spearman"]
    out = {}
    for k, nm in enumerate(names):
        lo, hi = np.nanpercentile(res[:, k], [2.5, 97.5])
        out[f"{nm}_CI_low"], out[f"{nm}_CI_high"] = lo, hi
    return out


# ---------------------------------------------------------------- agreement (alpha)
def alpha_table(ev):
    e = ev[ev["Score"].notna()]
    rows = []

    def alphas(g, prefix):
        w = g.pivot_table(index="Evaluator_ID", columns="Task_ID", values="Score", aggfunc="first")
        app = (w >= 1).astype(float).where(w.notna())
        q = w.where(w >= 1)
        r = {}
        for nm, data, lvl, dom in [
            ("alpha_applicability_nominal", app, "nominal", None),
            ("alpha_quality_ordinal", q, "ordinal", [1, 2, 3, 4, 5]),
            ("alpha_quality_interval", q, "interval", None),
            ("alpha_incl0_ordinal_secondary", w, "ordinal", [0, 1, 2, 3, 4, 5]),
        ]:
            if prefix and nm != "alpha_quality_ordinal":
                continue
            try:
                kw = {"value_domain": dom} if dom else {}
                r[prefix + nm] = krippendorff.alpha(reliability_data=data.values, level_of_measurement=lvl, **kw)
            except (ValueError, ZeroDivisionError):
                r[prefix + nm] = np.nan
        return r

    for p, g in e.groupby("Project"):
        row = {"Project": p, "N_evaluators": g["Evaluator_ID"].nunique()}
        row.update(alphas(g, ""))
        for st in STAGES:
            row.update(alphas(g[g["Stage"] == st], f"stage[{st}]."))
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- SQ3
def rank_biserial(d):
    d = d[d != 0]
    if len(d) == 0:
        return np.nan
    r = rankdata(np.abs(d))
    wp, wm = r[d > 0].sum(), r[d < 0].sum()
    return (wp - wm) / (wp + wm)


def paired_versions(t):
    cols = ["Evaluator_Applicable", "Platform_Applicable", "Evaluator_Quality", "Platform_Quality",
            "Evaluator_Applicable_Share", "Platform_Applicable_Share", "Evaluator_Mean_incl_0",
            "Platform_Mean_incl_0"]
    w = t.pivot_table(index=["Domain", "Stage", "Task"], columns="Version", values=cols, aggfunc="first")
    w.columns = [f"{a}|{b}" for a, b in w.columns]
    w = w.reset_index()
    for c in w.columns:
        if "Applicable|" in c:
            w[c] = w[c].astype(bool)
    return w


def sq3(t, ev):
    w = paired_versions(t)
    n_raters = ev[ev["Score"].notna()].groupby("Project")["Evaluator_ID"].nunique()
    n_r = {(domain_of(p), version_of(p)): n for p, n in n_raters.items()}
    specs = [
        ("Experts", "Quality (1-5, checks applicable in both versions)", "Evaluator_Applicable", "Evaluator_Quality"),
        ("Experts", "Applicability share", None, "Evaluator_Applicable_Share"),
        ("Experts", "Mean incl. 0 (secondary)", None, "Evaluator_Mean_incl_0"),
        ("Platform", "Quality (1-5, checks applicable in both versions)", "Platform_Applicable", "Platform_Quality"),
        ("Platform", "Applicability share", None, "Platform_Applicable_Share"),
        ("Platform", "Mean incl. 0 (secondary)", None, "Platform_Mean_incl_0"),
    ]
    rows = []
    groups = list(w.groupby("Domain", sort=False))
    order = list(DOMAIN.values())
    groups = sorted(groups, key=lambda x: order.index(x[0])) + [("ALL 5 PROJECTS (pooled checks)", w)]
    for side, outcome, app, val in specs:
        for dom, g in groups:
            if app:
                g = g[g[f"{app}|Before"] & g[f"{app}|After"]]
            d = (g[f"{val}|After"] - g[f"{val}|Before"]).values.astype(float)
            res = wilcoxon(d)  # SciPy defaults: zero_method='wilcox', correction=False, method='auto'
            pooled = dom.startswith("ALL")
            rows.append({
                "Side": side, "Outcome": outcome, "Project": dom,
                "N_raters_Before": None if pooled else (n_r[(dom, "Before")] if side == "Experts" else 5),
                "N_raters_After": None if pooled else (n_r[(dom, "After")] if side == "Experts" else 5),
                "N_check_pairs": len(d), "N_nonzero": int((d != 0).sum()),
                "Mean_Diff": d.mean(), "Median_Diff": np.median(d),
                "Wilcoxon_W": float(res.statistic), "p_value": float(res.pvalue),
                "Rank_biserial_r": rank_biserial(d),
            })
    return pd.DataFrame(rows)


def concordance(t):
    w = paired_versions(t)
    order = list(DOMAIN.values())
    rows, pooled = [], None
    groups = sorted(w.groupby("Domain"), key=lambda x: order.index(x[0])) + [("ALL 5 PROJECTS (pooled checks)", w)]
    for dom, g in groups:
        q = g[g["Evaluator_Applicable|Before"] & g["Evaluator_Applicable|After"]
              & g["Platform_Applicable|Before"] & g["Platform_Applicable|After"]]
        de = (q["Evaluator_Quality|After"] - q["Evaluator_Quality|Before"]).values.astype(float)
        dp = (q["Platform_Quality|After"] - q["Platform_Quality|Before"]).values.astype(float)
        both = (de != 0) & (dp != 0)
        rows.append({
            "Project": dom, "N_checks": len(q),
            "Expert_mean_change_quality": de.mean(), "Platform_mean_change_quality": dp.mean(),
            "Sign_agreement": (np.sign(de[both]) == np.sign(dp[both])).mean(),
            "Spearman": spearmanr(de, dp)[0],
            "Expert_mean_change_applicability_share":
                (g["Evaluator_Applicable_Share|After"] - g["Evaluator_Applicable_Share|Before"]).mean(),
            "Platform_mean_change_applicability_share":
                (g["Platform_Applicable_Share|After"] - g["Platform_Applicable_Share|Before"]).mean(),
        })
        pooled = (de, dp)
    de, dp = pooled
    rng = np.random.default_rng(SEED)
    bs = []
    for _ in range(N_BOOT):
        ix = rng.integers(0, len(de), len(de))
        bs.append(fast_spearman(de[ix], dp[ix]))
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    df = pd.DataFrame(rows)
    df["Spearman_CI_low"] = [np.nan] * (len(df) - 1) + [lo]
    df["Spearman_CI_high"] = [np.nan] * (len(df) - 1) + [hi]
    return df


# ---------------------------------------------------------------- SQ4
def sq4_scope(t):
    b = t[t["Evaluator_Applicable"] & t["Platform_Applicable"]
          & t["Platform_Quality_SD_Runs"].notna() & t["Evaluator_Quality_SD"].notna()]
    ps = b["Platform_Quality_SD_Runs"].values.astype(float)
    es = b["Evaluator_Quality_SD"].values.astype(float)
    ps_t, es_t = np.round(ps, SD_DECIMALS), np.round(es, SD_DECIMALS)  # floating-point ties
    return {
        "N_checks": len(b),
        "Mean_platform_SD": ps.mean(),
        "Mean_evaluator_SD": es.mean(),
        "RMS_ratio": np.sqrt((ps ** 2).mean() / (es ** 2).mean()),
        "Share_platform_SD_lt_evaluator_SD": (ps_t < es_t).mean(),
        "Share_platform_SD_eq_0": (ps == 0).mean(),
        "Wilcoxon_p": float(wilcoxon(ps_t, es_t).pvalue),
        "Applicability_consistency_platform": t["Platform_Applicability_Consistency"].mean(),
        "Applicability_consistency_evaluators": t["Evaluator_Applicability_Consistency"].mean(),
    }


# ---------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pl, ev, prof = load()
    t = check_table(pl, ev)
    t.to_csv(OUT / "check_table.csv", index=False)
    vals = {}

    # evaluators per artefact and counts
    e = ev[ev["Score"].notna()]
    per = e.groupby("Project")["Evaluator_ID"].nunique().rename("N_evaluators").reset_index()
    per["Domain"] = per["Project"].map(domain_of)
    per["Version"] = per["Project"].map(version_of)
    per.to_csv(OUT / "evaluators_per_artefact.csv", index=False)
    for _, r in per.iterrows():
        vals[f"evaluators_per_artefact.{r.Domain} {r.Version}"] = int(r.N_evaluators)
    vals["counts.evaluators"] = int(ev["Evaluator_ID"].nunique())
    vals["counts.artefact_evaluations"] = int(ev.groupby(["Project", "Evaluator_ID"]).ngroups)
    vals["counts.evaluator_workbook_pairs"] = int(ev.groupby(["Workbook", "Evaluator_ID"]).ngroups)
    vals["counts.team_submissions"] = int((prof["Team_Size"].fillna(0) > 1).sum())
    vals["counts.platform_scans"] = int(pl.groupby(["Project", "Run"]).ngroups)
    main_projects = sorted(per.loc[per["N_evaluators"] >= 5, "Project"])
    vals["counts.MAIN_artefacts"] = len(main_projects)

    # agreement
    al = alpha_table(ev)
    al.to_csv(OUT / "agreement_alpha.csv", index=False)
    for _, r in al.iterrows():
        dv = f"{domain_of(r.Project)} {version_of(r.Project)}"
        for c in ["alpha_applicability_nominal", "alpha_quality_ordinal", "alpha_quality_interval"]:
            vals[f"alpha.{dv}.{c}"] = r[c]

    # SQ1
    m = t[t["Project"].isin(main_projects)]
    t_wo = check_table(pl, ev[ev["Evaluator_ID"] != "EV-08"])
    scopes = [("MAIN", m, True), ("ALL10", t, True),
              ("SENS_without_EV-08", t_wo[t_wo["Project"].isin(main_projects)], True)]
    scopes += [(f"STAGE[{s}]", m[m["Stage"] == s], False) for s in STAGES]
    rows = []
    for nm, d, boot in scopes:
        r = {"Scope": nm, **sq1(d)}
        if boot:
            r.update(sq1_bootstrap(d))
        rows.append(r)
        for k, v in r.items():
            if k != "Scope":
                vals[f"sq1.{nm}.{k}"] = v
    pd.DataFrame(rows).to_csv(OUT / "sq1_overall.csv", index=False)
    pa = pd.DataFrame([{"Project": p, **sq1(g)} for p, g in t.groupby("Project")])
    pa.to_csv(OUT / "sq1_per_artefact.csv", index=False)

    # SQ3
    s3 = sq3(t, ev)
    s3.to_csv(OUT / "sq3_before_after.csv", index=False)
    for _, r in s3.iterrows():
        o = r.Outcome.split(" (")[0]
        for c in ["N_check_pairs", "Mean_Diff", "Wilcoxon_W", "p_value", "Rank_biserial_r"]:
            vals[f"sq3.{r.Side}.{o}.{r.Project}.{c}"] = r[c]
    cc = concordance(t)
    cc.to_csv(OUT / "sq3_concordance.csv", index=False)
    for _, r in cc.iterrows():
        for c in cc.columns[1:]:
            vals[f"concordance.{r.Project}.{c}"] = r[c]

    # SQ4
    rows = [{"Scope": "MAIN", **sq4_scope(m)}, {"Scope": "ALL10", **sq4_scope(t)}]
    rows += [{"Scope": f"STAGE[{s}]", **sq4_scope(m[m["Stage"] == s])} for s in STAGES]
    for v in ["Before", "After"]:
        for dmn in DOMAIN.values():
            g = t[(t["Domain"] == dmn) & (t["Version"] == v)]
            rows.append({"Scope": f"{dmn} - {v}", **sq4_scope(g)})
    s4 = pd.DataFrame(rows)
    s4.to_csv(OUT / "sq4_consistency.csv", index=False)
    for _, r in s4.iterrows():
        for c in s4.columns[1:]:
            vals[f"sq4.{r.Scope}.{c}"] = r[c]

    def clean(v):
        if isinstance(v, (np.floating, float)):
            return None if np.isnan(v) else float(v)
        if isinstance(v, (np.integer,)):
            return int(v)
        if isinstance(v, (np.bool_,)):
            return bool(v)
        return v
    (OUT / "reproduced_values.json").write_text(
        json.dumps({k: clean(v) for k, v in vals.items()}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Recomputed tables written to {OUT.relative_to(ROOT)}/ ({len(vals)} values)")
    mm = vals
    print(f"MAIN: N={mm['sq1.MAIN.P2_N']} bias={mm['sq1.MAIN.P2_bias']:.2f} MAE={mm['sq1.MAIN.P2_MAE']:.2f} "
          f"typical={mm['sq1.MAIN.P2_typical_evaluator_MAE']:.2f} Spearman={mm['sq1.MAIN.P2_spearman']:.2f} "
          f"P1 agreement={mm['sq1.MAIN.P1_agreement']:.2f}")
    k = "concordance.ALL 5 PROJECTS (pooled checks)."
    print(f"Concordance: sign agreement={mm[k + 'Sign_agreement']:.2f} Spearman={mm[k + 'Spearman']:.3f} "
          f"(95% CI {mm[k + 'Spearman_CI_low']:.2f}-{mm[k + 'Spearman_CI_high']:.2f})")
    print(f"SQ4 RMS ratio (MAIN) = {mm['sq4.MAIN.RMS_ratio']:.2f}")


if __name__ == "__main__":
    main()
