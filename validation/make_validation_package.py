"""
make_validation_package.py — builds the double-extraction (two-person) validation package.

Design ("key-locked independent re-extraction", Buscemi et al. 2006; Mathes et al. 2017):
  * 20% of eligible studies (n = 39 of ~190), stratified by species group and paper type, seed 2026.
  * For each sampled study, up to 20 comparison rows are listed with their KEYS only
    (dataset, trait, environment, CV scheme, method, baseline) — no values. Each extractor independently
    fills the values from the PDF. They may add rows the AI missed in sheet 'missed_rows'.
  * Study-level audit items (tuning symmetry, leakage risk, ...) are filled independently by both people.
Outputs: Extractor_A.xlsx, Extractor_B.xlsx (identical, blank), sample_list.csv, _ai_reference.csv (hidden key->AI values,
used only by compute_agreement.py — do NOT give it to the extractors).
"""
import os, numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "validation")
E = pd.read_csv(os.path.join(BASE, "analysis", "data", "effects_all.csv"))
S = pd.read_csv(os.path.join(BASE, "analysis", "data", "studies.csv"))
IDX = pd.read_csv(os.path.join(BASE, "PAPER_INDEX.csv"))
rng = np.random.default_rng(2026)

elig = S[(S.eligible_meta.fillna("").str.lower() != "no") & S.pid.isin(E[E.r_m.notna() & E.r_b.notna()].pid)].copy()
elig["stratum"] = elig.group.fillna("other").str.lower().replace({"poultry": "animal", "livestock": "animal", "aquaculture": "animal",
                                                                     "tree": "plant", "forage": "plant", "crop": "plant"})
elig["ptype"] = np.where(elig.paper_type.fillna("").str.contains("method"), "method", "benchmark/application")
n_target = int(round(0.20 * len(S)))
sample = (elig.groupby(["stratum", "ptype"], group_keys=False)
              .apply(lambda g: g.sample(n=max(1, int(round(len(g) / len(elig) * n_target))), random_state=2026)))
if len(sample) > n_target: sample = sample.sample(n=n_target, random_state=2026)
sample = sample.sort_values("pid")
fn = IDX.set_index("id").file
sample["pdf_file"] = sample.pid.map(fn)
sample[["pid", "first_author", "pub_year", "journal_final", "stratum", "ptype", "pdf_file"]].to_csv(os.path.join(OUT, "sample_list.csv"), index=False)

KEYS = ["pid", "dataset_id", "trait", "environment", "cv_scheme", "baseline_name", "method_name"]
VALS = ["baseline_r", "method_r", "metric", "n_train", "n_test", "n_markers", "h2", "value_source_page"]
rows = []
for pid in sample.pid:
    d = E[(E.pid == pid) & E.r_m.notna() & E.r_b.notna()]
    if len(d) > 20: d = d.sample(n=20, random_state=2026)
    rows.append(d)
R = pd.concat(rows).reset_index(drop=True)
R.insert(0, "row_id", [f"V{i+1:04d}" for i in range(len(R))])
R[["row_id"] + KEYS + ["baseline_r", "method_r", "metric", "n_train", "n_test", "n_markers", "h2", "page"]].to_csv(
    os.path.join(OUT, "_ai_reference.csv"), index=False)

AUDIT = [("tuning_symmetry", ["symmetric", "asymmetric_favours_new", "asymmetric_favours_baseline", "unclear", "not_applicable"]),
         ("leakage_risk", ["low", "medium", "high", "unclear"]),
         ("validation_design", ["random_cv", "structured_cv", "forward", "independent", "mixed"]),
         ("baseline_included", ["GBLUP", "rrBLUP", "other_linear", "Bayes_only", "none"]),
         ("independent_test", ["yes", "no"]), ("reports_n", ["yes", "no", "partial"]), ("reports_markers", ["yes", "no", "partial"]),
         ("reports_h2", ["yes", "no", "partial"]), ("reports_sd_se", ["yes", "no", "partial"]),
         ("open_data", ["yes", "no", "partial", "on_request"]), ("open_code", ["yes", "no", "partial", "on_request"])]

HEAD = PatternFill("solid", fgColor="2A78D6"); KEYF = PatternFill("solid", fgColor="EAF2FC"); FILL = PatternFill("solid", fgColor="FFF8E1")
def build(path, who):
    wb = Workbook()
    ws = wb.active; ws.title = "README"
    txt = [f"G2P meta-analysis — independent double extraction ({who})",
           "Work ALONE. Do not look at the other extractor's file or at the AI extraction until both files are finished.",
           "Sheet 'effects': blue columns are fixed keys (which comparison). Fill the yellow columns from the PDF.",
           "  baseline_r / method_r: the accuracy (Pearson r unless 'metric' says otherwise) exactly as printed, 2-3 decimals.",
           "  If the value is not in the paper, or the row does not exist in the paper, write NR and explain in 'comment'.",
           "  value_source_page: e.g. 'Table 3 p7' or 'Fig 2 p6 (read from bar label)'.",
           "Sheet 'missed_rows': comparisons (method vs baseline, same split) that you find in the paper but are NOT listed.",
           "Sheet 'studies': one row per paper; choose codes from the drop-down lists (definitions in VALIDATION_GUIDE.md).",
           "Save as Extractor_A_<initials>.xlsx / Extractor_B_<initials>.xlsx and return it."]
    for i, t in enumerate(txt, 1):
        ws.cell(i, 1, t).font = Font(bold=(i == 1), size=12 if i == 1 else 10)
    ws.column_dimensions["A"].width = 120
    # effects
    we = wb.create_sheet("effects")
    cols = ["row_id"] + KEYS + VALS + ["comment"]
    for j, c in enumerate(cols, 1):
        cell = we.cell(1, j, c); cell.font = Font(bold=True, color="FFFFFF"); cell.fill = HEAD
        we.column_dimensions[cell.column_letter].width = 14 if c not in ("method_name", "baseline_name", "trait", "comment") else 30
    for i, r in R.iterrows():
        for j, c in enumerate(cols, 1):
            v = r[c] if c in KEYS + ["row_id"] else None
            cell = we.cell(i + 2, j, None if (v is None or (isinstance(v, float) and np.isnan(v))) else v)
            cell.fill = KEYF if c in KEYS + ["row_id"] else FILL
    dvm = DataValidation(type="list", formula1='"pearson,spearman,accuracy_r_over_sqrt_h2,other"', allow_blank=True)
    we.add_data_validation(dvm); mcol = we.cell(1, cols.index("metric") + 1).column_letter
    dvm.add(f"{mcol}2:{mcol}{len(R)+1}")
    we.freeze_panes = "C2"
    # missed rows
    wm = wb.create_sheet("missed_rows")
    for j, c in enumerate(["pid"] + KEYS[1:] + VALS + ["comment"], 1):
        cell = wm.cell(1, j, c); cell.font = Font(bold=True, color="FFFFFF"); cell.fill = HEAD
    # studies
    wsx = wb.create_sheet("studies")
    scol = ["pid", "first_author", "pub_year", "pdf_file"] + [a for a, _ in AUDIT] + ["comment"]
    for j, c in enumerate(scol, 1):
        cell = wsx.cell(1, j, c); cell.font = Font(bold=True, color="FFFFFF"); cell.fill = HEAD
        wsx.column_dimensions[cell.column_letter].width = 22
    for i, r in enumerate(sample.itertuples(), 2):
        for j, c in enumerate(["pid", "first_author", "pub_year", "pdf_file"], 1):
            wsx.cell(i, j, getattr(r, c)).fill = KEYF
    for a, opts in AUDIT:
        dv = DataValidation(type="list", formula1='"' + ",".join(opts) + '"', allow_blank=True)
        wsx.add_data_validation(dv); col = wsx.cell(1, scol.index(a) + 1).column_letter
        dv.add(f"{col}2:{col}{len(sample)+1}")
        for i in range(2, len(sample) + 2): wsx[f"{col}{i}"].fill = FILL
    wb.save(path)

build(os.path.join(OUT, "Extractor_A.xlsx"), "Extractor A")
build(os.path.join(OUT, "Extractor_B.xlsx"), "Extractor B")
print(f"sampled {len(sample)} studies ({sample.stratum.value_counts().to_dict()}), {len(R)} key-locked rows")
