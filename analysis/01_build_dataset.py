"""
01_build_dataset.py — merge extraction sheets + online metadata, compute effect sizes.

Inputs : extraction/B*_effects.csv, extraction/B*_studies.csv,
         data_online/crossref_metadata.csv, data_online/openalex_metadata.csv
Outputs: analysis/data/effects_all.csv      (every extracted row, harmonised)
         analysis/data/effects_meta.csv     (rows usable for Fisher-z meta-analysis)
         analysis/data/studies.csv          (one row per paper, audit + metadata)
         analysis/data/build_log.txt        (row accounting -> PRISMA-style inclusion of estimates)

Effect size:  yi = atanh(r_method) - atanh(r_baseline)
Variance   :  vi = 2(1 - rho)/(n_eff - 3), rho = 0.8 (paired correlation; sensitivity 0.5, 0.9)
              n_eff = n_test (one test fold/set) -> n_total/k -> 0.2*n_total -> study median -> global median
"""
import glob, os, re, sys
import numpy as np, pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "analysis", "data"); os.makedirs(OUT, exist_ok=True)
RHO = float(os.environ.get("G2P_RHO", 0.8))
log = []
def L(msg): log.append(msg); print(msg)

# ---------------------------------------------------------------- load
# B* = main extraction; R* = recovery (figure labels/digitised figures/supplements) and re-extraction of published versions
eff_files = sorted(glob.glob(os.path.join(BASE, "extraction", "B*_effects.csv"))) + sorted(glob.glob(os.path.join(BASE, "extraction", "R*_effects.csv")))
E = pd.concat([pd.read_csv(f, dtype=str).assign(batch=os.path.basename(f).split("_")[0]) for f in eff_files], ignore_index=True)
stu_files = sorted(glob.glob(os.path.join(BASE, "extraction", "B*_studies.csv"))) + sorted(glob.glob(os.path.join(BASE, "extraction", "R*_studies.csv")))
S = pd.concat([pd.read_csv(f, dtype=str) for f in stu_files], ignore_index=True).drop_duplicates("pid", keep="last")
E["value_source"] = E.value_source.fillna("").str.strip().str.lower()
# ---- de-duplication between main (B*) and recovery (R*) rows
_n0 = len(E)
_norm = lambda s: s.fillna("").astype(str).str.lower().str.replace(r"[^a-z0-9]+", "", regex=True)
E["_key"] = (E.pid + "|" + _norm(E.dataset_id) + "|" + _norm(E.trait) + "|" + _norm(E.environment) + "|" + _norm(E.cv_scheme)
             + "|" + _norm(E.method_name) + "|" + _norm(E.baseline_name))
E["_isR"] = E.batch.str.startswith("R")
# a recovery row that repeats a comparison already in the main extraction (same key) is dropped; rows within one batch are never merged
_bkeys = set(E.loc[~E._isR, "_key"])
_dupR = E._isR & E._key.isin(_bkeys)
E = E[~_dupR]
# aggregate rows (trait = mean/average across traits) are superseded when recovery added >= 3 per-trait rows for that paper
agg = _norm(E.trait).str.contains("mean|average|across|alltraits|overall")
r_traits = E[E._isR].groupby("pid").trait.nunique()
superseded = (~E._isR) & agg & E.pid.map(r_traits).fillna(0).ge(3)
E = E[~superseded].drop(columns=["_key", "_isR"])
# explicitly superseded main rows (documented by the recovery extractors)
SUPERSEDED = [
    ("B20", "P157", None, "text rows used a mislabelled PBLUP baseline; replaced by R13 figure-label rows vs GBLUP"),
    ("B23", "P183", "forward_time", "forward rows were averages of R13 per-year-pair rows"),
]
for b, pid, cv, why in SUPERSEDED:
    m = E.batch.eq(b) & E.pid.eq(pid) & (E.cv_scheme.eq(cv) if cv else True)
    print(f"superseded: {int(m.sum())} rows {b}/{pid} ({why})")
    E = E[~m]
print(f"de-duplication: removed {_n0 - len(E)} rows ({int(_dupR.sum())} recovery rows repeating main rows; {int(superseded.sum())} aggregate rows superseded by per-trait recovery rows)")
L(f"extracted rows: {len(E)} from {E.pid.nunique()} papers; study rows: {len(S)}")

num = ["h2", "n_total", "n_train", "n_test", "k_folds", "cv_reps", "n_markers", "baseline_r", "baseline_se",
       "method_r", "method_se", "other_metric_baseline", "other_metric_method", "page"]
for c in num:
    E[c] = pd.to_numeric(E[c].astype(str).str.replace(",", "").str.extract(r"(-?\d+\.?\d*(?:[eE]-?\d+)?)")[0], errors="coerce")
for c in ["method_family", "metric", "cv_scheme", "value_source", "group", "extra_inputs", "extra_inputs_in_baseline",
          "trait_category", "method_subfamily", "baseline_name", "method_name"]:
    E[c] = E[c].fillna("").str.strip()

# ---------------------------------------------------------------- harmonise codes
def fam(row):
    f = row.method_family.replace(" ", "")
    if f in ("LMM/K", "Bayes", "ML", "DL", "INT"):
        return f
    sub = row.method_subfamily.lower()
    if any(k in sub for k in ["mlp", "cnn", "lstm", "transformer", "gnn", "dnn", "autoenc", "deep"]): return "DL"
    if any(k in sub for k in ["svr", "svm", "rf", "gbm", "xgb", "lightgbm", "knn", "pls", "lasso", "stack", "ensemble", "krr"]): return "ML"
    if sub.startswith("bayes") or sub in ("bl", "brr"): return "Bayes"
    return "LMM/K" if sub else "unknown"
E["family"] = E.apply(fam, axis=1)

def norm_inputs(s):
    s = s.lower().replace(" ", "")
    return "none" if s in ("", "nan", "none", "na") else "+".join(sorted(set(re.split(r"[+;,]", s))))
E["xin_m"] = E.extra_inputs.map(norm_inputs)
E["xin_b"] = E.extra_inputs_in_baseline.map(norm_inputs)
E["extra_info_contrast"] = (E.xin_m != E.xin_b) | (E.family == "INT")

def cv_class(s):
    s = s.lower()
    if any(k in s for k in ["forward", "independent", "across_population", "cluster", "cv0", "cv00"]): return "structured/forward"
    if "cv2" in s: return "CV2"
    if s: return "random"
    return "unknown"
E["cv_class"] = E.cv_scheme.map(cv_class)

def subclass(row):
    """finer family for figures: kernels vs additive-equivalent inside LMM/K"""
    s = (row.method_subfamily + " " + row.method_name).lower()
    if row.family == "LMM/K":
        if any(k in s for k in ["rkhs", "gauss", "arc", "kernel", "egblup", "epist", "ade", "dominan", "_ad", "gk", "ak", "haplo", "aa"]):
            return "Kernel/non-additive LMM"
        if "ss" in s and "gblup" in s: return "Single-step"
        return "Additive LMM variant"
    return {"Bayes": "Bayesian", "ML": "Classical ML", "DL": "Deep learning", "INT": "Integrative"}.get(row.family, row.family)
E["family2"] = E.apply(subclass, axis=1)

def base_type(s):
    s = s.lower()
    if any(k in s for k in ["gblup", "rrblup", "rr-blup", "ridge", "g-blup", "gbluP".lower(), "snp-blup", "rr_blup", "blup"]): return "GBLUP/rrBLUP"
    if "bayes" in s or s in ("bl", "brr") or "lasso" in s: return "Bayesian"
    return "other"
E["baseline_type"] = E.baseline_name.map(base_type)

def ml_sub(row):
    s = (row.method_subfamily + " " + row.method_name).lower()
    for k, lab in [("brnn", "MLP/DNN"), ("rbfnn", "MLP/DNN"), ("rbf_n", "MLP/DNN"), ("rnn", "RNN/LSTM"),
                   ("mcrank", "Other ML"), ("mars", "Other ML"), ("automl", "AutoML"), ("tpot", "AutoML"), ("exautogp", "AutoML"),
                   ("transformer", "Transformer/attention"), ("attention", "Transformer/attention"), ("former", "Transformer/attention"),
                   ("lstm", "RNN/LSTM"), ("gnn", "GNN"), ("graph", "GNN"), ("lcnn", "CNN"), ("cnn", "CNN"), ("conv", "CNN"),
                   ("hybrid", "Hybrid DL+GBLUP"), ("deepgblup", "Hybrid DL+GBLUP"), ("mlp", "MLP/DNN"), ("dnn", "MLP/DNN"), ("ann", "MLP/DNN"), ("neural", "MLP/DNN"), ("bnn", "MLP/DNN"),
                   ("stack", "Stacking/ensemble"), ("ensemble", "Stacking/ensemble"), ("xgb", "Boosting"), ("lightgbm", "Boosting"), ("gbm", "Boosting"),
                   ("boost", "Boosting"), ("gb", "Boosting"), ("random forest", "Random forest"), ("rf", "Random forest"), ("svr", "SVR/SVM"), ("svm", "SVR/SVM"),
                   ("krr", "Kernel ridge"), ("kernel ridge", "Kernel ridge"), ("knn", "KNN"), ("pls", "PLS"), ("lasso", "LASSO/EN"), ("elastic", "LASSO/EN"), ("en", "LASSO/EN")]:
        if k in s:
            return lab
    return "other"
E["algo"] = E.apply(lambda r: ml_sub(r) if r.family in ("ML", "DL") else r.family2, axis=1)

# ---------------------------------------------------------------- convert metrics to r
E["r_b"] = E.baseline_r; E["r_m"] = E.method_r
acc = E.metric.eq("accuracy_r_over_sqrt_h2")
E.loc[acc & E.h2.notna(), "r_b"] = E.loc[acc & E.h2.notna(), "baseline_r"] * np.sqrt(E.loc[acc & E.h2.notna(), "h2"])
E.loc[acc & E.h2.notna(), "r_m"] = E.loc[acc & E.h2.notna(), "method_r"] * np.sqrt(E.loc[acc & E.h2.notna(), "h2"])
E.loc[acc & E.h2.isna(), ["r_b", "r_m"]] = np.nan

# ---------------------------------------------------------------- study-level merge
S["year"] = pd.to_numeric(S.year, errors="coerce")
cr = pd.read_csv(os.path.join(BASE, "data_online", "crossref_metadata.csv"), dtype=str)
oa = pd.read_csv(os.path.join(BASE, "data_online", "openalex_metadata.csv"), dtype=str)
meta = cr[["id", "journal", "year", "publisher", "cited_by", "type"]].rename(columns={"id": "pid", "year": "cr_year", "type": "cr_type", "journal": "cr_journal"})
meta = meta.merge(oa[["id", "oa_journal", "oa_year", "oa_cited_by", "oa_country_first", "src_2yr_mean_citedness", "src_h_index"]].rename(columns={"id": "pid"}), on="pid", how="left")
S = S.merge(meta, on="pid", how="left")
S["pub_year"] = pd.to_numeric(S.oa_year, errors="coerce").fillna(pd.to_numeric(S.cr_year, errors="coerce")).fillna(S.year)
S["journal_final"] = S.oa_journal.fillna(S.cr_journal).fillna(S.journal)
S["journal_impact_2yr"] = pd.to_numeric(S.src_2yr_mean_citedness, errors="coerce")
S["preprint_pdf"] = False  # P165/P169 preprints replaced by published versions (Sci Rep 2026; G3 2021) on 2026-12-06
for c in ["tuning_symmetry", "leakage_risk", "eligible_meta", "validation_design", "open_code", "open_data"]:
    S[c] = S[c].fillna("").str.strip().str.lower()
E = E.merge(S[["pid", "pub_year", "journal_final", "journal_impact_2yr", "tuning_symmetry", "leakage_risk", "eligible_meta",
               "paper_type", "validation_design", "preprint_pdf"]], on="pid", how="left")

# ---------------------------------------------------------------- effect sizes
def n_eff(r):
    if pd.notna(r.n_test) and r.n_test > 3: return r.n_test, "n_test"
    if pd.notna(r.n_total) and pd.notna(r.k_folds) and r.k_folds > 1: return r.n_total / r.k_folds, "n_total/k"
    if pd.notna(r.n_total): return 0.2 * r.n_total, "0.2*n_total"
    return np.nan, "missing"
tmp = E.apply(n_eff, axis=1, result_type="expand"); E["n_eff"], E["n_eff_source"] = tmp[0], tmp[1]
med_study = E.groupby("pid").n_eff.transform("median")
E.loc[E.n_eff.isna() & med_study.notna(), "n_eff_source"] = "study_median"
E["n_eff"] = E.n_eff.fillna(med_study)
gmed = E.n_eff.median()
E.loc[E.n_eff.isna(), "n_eff_source"] = "global_median"
E["n_eff"] = E.n_eff.fillna(gmed).clip(lower=10)

clip = lambda r: np.clip(r, -0.995, 0.995)
E["yi"] = np.arctanh(clip(E.r_m)) - np.arctanh(clip(E.r_b))
E["vi"] = 2 * (1 - RHO) / (E.n_eff - 3)
E["dr"] = E.r_m - E.r_b
E["above_sqrt_h2"] = (E.h2.notna()) & ((E.r_m > np.sqrt(E.h2) + 0.05) | (E.r_b > np.sqrt(E.h2) + 0.05))
E["dataset_key"] = E.pid + "|" + E.dataset_id.fillna("") + "|" + E.trait.fillna("")
E["log_ntrain"] = np.log10(E.n_train.where(E.n_train > 0))
E["log_nmark"] = np.log10(E.n_markers.where(E.n_markers > 0))

# ---------------------------------------------------------------- inclusion of estimates
E["excl_reason"] = ""
def ex(mask, why):
    m = mask & E.excl_reason.eq("")
    E.loc[m, "excl_reason"] = why
    L(f"  excluded {m.sum():5d} rows: {why}")
L(f"\nInclusion of estimates (rho={RHO}):")
ex(E.eligible_meta.eq("no"), "paper not eligible (review/software/simulation-only/no baseline)")
ex(E.value_source.isin(["figure_only", "supplement_only"]), "value only in figure/supplement (not yet digitised)")
ex(E.r_b.isna() | E.r_m.isna(), "no correlation-type metric (MSE/AUC/kappa/NRMSE only) or missing value")
ex(E.group.str.lower().eq("simulated") | E.dataset_id.fillna("").str.lower().str.contains("sim|qtlmas"), "simulated data")
ex(E.method_name.str.lower().str.strip() == E.baseline_name.str.lower().str.strip(), "method identical to baseline")
ex(E.family.eq("unknown"), "method family not codable")
# QC rule (RQ4 'baseline quality'): broken baseline = method-only contrast where baseline r < 0.15 while at least TWO
# other methods on the same split (dataset-trait x CV scheme x environment) reach r > 0.5 -> failed baseline fit, not a
# method effect. These rows are excluded from the main analysis and re-added in a sensitivity analysis.
ok = E.excl_reason.eq("")
E["split_key"] = E.dataset_key + "|" + E.cv_scheme.fillna("") + "|" + E.environment.fillna("").astype(str)
n_hi = E[ok].groupby("split_key").r_m.transform(lambda r: (r > 0.5).sum())
E["broken_baseline"] = False
E.loc[ok, "broken_baseline"] = (E.loc[ok, "r_b"] < 0.15) & (n_hi >= 2) & (~E.loc[ok, "extra_info_contrast"])
E[E.excl_reason.eq("")].to_csv(os.path.join(OUT, "effects_meta_incl_broken_baseline.csv"), index=False)
ex(E.broken_baseline.astype(bool), "QC: broken baseline (r_b<0.15 while others >0.5 on same data)")
M = E[E.excl_reason.eq("")].copy()
L(f"usable estimates: {len(M)} from {M.pid.nunique()} studies, {M.dataset_key.nunique()} dataset-traits")
L(f"  of which method-only contrasts (same inputs): {(~M.extra_info_contrast).sum()}  |  extra-information contrasts: {M.extra_info_contrast.sum()}")
L("n_eff source: " + M.n_eff_source.value_counts().to_dict().__repr__())

E.to_csv(os.path.join(OUT, "effects_all.csv"), index=False)
M.to_csv(os.path.join(OUT, "effects_meta.csv"), index=False)
S.to_csv(os.path.join(OUT, "studies.csv"), index=False)
open(os.path.join(OUT, "build_log.txt"), "w", encoding="utf-8").write("\n".join(log))
