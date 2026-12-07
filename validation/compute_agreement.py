"""
compute_agreement.py — inter-extractor agreement for the double-extraction sample.

Usage (from Review_Workspace/):  python validation/compute_agreement.py validation/Extractor_A_xx.xlsx validation/Extractor_B_yy.xlsx
Outputs (validation/results/):
  agreement_summary.md        numbers for the Methods/Results text (Section 3.5 / 4.1)
  value_discrepancies.csv     rows where A and B differ by > 0.01 (or NR vs value) -> resolve by consensus / third person
  audit_discrepancies.csv     study-level items where A and B disagree
Statistics: % exact (|diff| <= 0.005), % within 0.01, ICC(2,1) absolute agreement (Shrout & Fleiss 1979),
Bland–Altman bias and 95% limits; Cohen's kappa (unweighted) and % agreement for categorical audit items.
The AI extraction (_ai_reference.csv) is compared with each human and with the consensus to report AI accuracy.
"""
import os, sys, numpy as np, pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "validation", "results"); os.makedirs(OUT, exist_ok=True)
fa, fb = sys.argv[1], sys.argv[2]
AI = pd.read_csv(os.path.join(BASE, "validation", "_ai_reference.csv"))

def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", ".").str.extract(r"(-?\d*\.?\d+)")[0], errors="coerce")

def icc21(x, y):
    d = np.column_stack([x, y]); d = d[~np.isnan(d).any(1)]
    n, k = d.shape
    if n < 3: return np.nan
    gm = d.mean(); msr = k * ((d.mean(1) - gm) ** 2).sum() / (n - 1); msc = n * ((d.mean(0) - gm) ** 2).sum() / (k - 1)
    sse = ((d - d.mean(1, keepdims=True) - d.mean(0, keepdims=True) + gm) ** 2).sum(); mse = sse / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)

def kappa(a, b):
    m = a.notna() & b.notna() & (a != "") & (b != ""); a, b = a[m].str.lower().str.strip(), b[m].str.lower().str.strip()
    if len(a) < 2: return np.nan, np.nan, 0
    po = (a == b).mean(); cats = set(a) | set(b)
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0, po, len(a)

def compare(x, y, label):
    x, y = num(x), num(y); m = x.notna() & y.notna(); d = (x - y)[m]
    return dict(comparison=label, n_pairs=int(m.sum()), pct_exact=100 * (d.abs() <= 0.005).mean(), pct_within_001=100 * (d.abs() <= 0.0101).mean(),
                icc=icc21(x[m].values, y[m].values), bias=d.mean(), loa_low=d.mean() - 1.96 * d.std(), loa_high=d.mean() + 1.96 * d.std())

A = pd.read_excel(fa, sheet_name="effects"); B = pd.read_excel(fb, sheet_name="effects")
J = A.merge(B, on="row_id", suffixes=("_A", "_B")).merge(AI, on="row_id", how="left")
res = []
for v in ["baseline_r", "method_r"]:
    res.append(compare(J[f"{v}_A"], J[f"{v}_B"], f"{v}: A vs B"))
    res.append(compare(J[f"{v}_A"], J[v], f"{v}: A vs AI"))
    res.append(compare(J[f"{v}_B"], J[v], f"{v}: B vs AI"))
# effect size (delta z) agreement
for who in ["A", "B"]:
    J[f"dz_{who}"] = np.arctanh(num(J[f"method_r_{who}"]).clip(-.995, .995)) - np.arctanh(num(J[f"baseline_r_{who}"]).clip(-.995, .995))
J["dz_AI"] = np.arctanh(J.method_r.clip(-.995, .995)) - np.arctanh(J.baseline_r.clip(-.995, .995))
res.append(compare(J.dz_A, J.dz_B, "Δz: A vs B")); res.append(compare(J.dz_A, J.dz_AI, "Δz: A vs AI")); res.append(compare(J.dz_B, J.dz_AI, "Δz: B vs AI"))
V = pd.DataFrame(res)

disc = J[((num(J.baseline_r_A) - num(J.baseline_r_B)).abs() > 0.0101) | ((num(J.method_r_A) - num(J.method_r_B)).abs() > 0.0101) |
         (num(J.method_r_A).isna() != num(J.method_r_B).isna())]
disc.to_csv(os.path.join(OUT, "value_discrepancies.csv"), index=False)

SA = pd.read_excel(fa, sheet_name="studies"); SB = pd.read_excel(fb, sheet_name="studies")
SJ = SA.merge(SB, on="pid", suffixes=("_A", "_B"))
items = [c[:-2] for c in SJ.columns if c.endswith("_A") and c[:-2] not in ("first_author", "pub_year", "pdf_file", "comment")]
K = []; AD = []
for it in items:
    k, po, n = kappa(SJ[f"{it}_A"].astype(str).replace("nan", ""), SJ[f"{it}_B"].astype(str).replace("nan", ""))
    K.append(dict(item=it, n=n, pct_agreement=100 * po if po == po else np.nan, kappa=k))
    dd = SJ[SJ[f"{it}_A"].astype(str).str.lower() != SJ[f"{it}_B"].astype(str).str.lower()][["pid", f"{it}_A", f"{it}_B"]]
    for r in dd.itertuples(): AD.append(dict(pid=r.pid, item=it, A=r[2], B=r[3]))
K = pd.DataFrame(K); pd.DataFrame(AD).to_csv(os.path.join(OUT, "audit_discrepancies.csv"), index=False)
missA = len(pd.read_excel(fa, sheet_name="missed_rows").dropna(how="all")); missB = len(pd.read_excel(fb, sheet_name="missed_rows").dropna(how="all"))

md = ["# Double-extraction agreement\n", f"Studies: {SJ.pid.nunique()} · key-locked rows: {len(J)} · rows added as missed: A = {missA}, B = {missB}\n",
      "## Numeric values\n", V.round(3).to_markdown(index=False), "\n## Study-level audit items (Cohen's kappa)\n", K.round(3).to_markdown(index=False),
      f"\nValue discrepancies to resolve: {len(disc)} rows → value_discrepancies.csv; audit discrepancies: {len(AD)} → audit_discrepancies.csv"]
open(os.path.join(OUT, "agreement_summary.md"), "w", encoding="utf-8").write("\n".join(md))
print("\n".join(md))
