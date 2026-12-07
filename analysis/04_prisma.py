"""04_prisma.py — PRISMA 2020 flow diagram (Fig 3) in the house style (lavender flow, rose exclusions, sand inclusions,
pale-blue phase labels, black Times New Roman text). Counts from the authors' screening; n in meta-analysis from the data."""
import os, sys
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figstyle import setup, save, rbox, text, arrow, BLACK
setup()
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = pd.read_csv(os.path.join(BASE, "analysis", "data", "effects_meta.csv"))
C = dict(scopus=1378, wos=400, dup=278, other_removed=50, excl_tiab=900, not_retrieved=40,
         excl_relevance=150, excl_not_ml=100, excl_details=68, included=192)
C["identified"] = C["scopus"] + C["wos"]; C["removed"] = C["dup"] + C["other_removed"]
C["screened"] = C["identified"] - C["removed"]; C["sought"] = C["screened"] - C["excl_tiab"]
C["assessed"] = C["sought"] - C["not_retrieved"]; C["excl_ft"] = C["excl_relevance"] + C["excl_not_ml"] + C["excl_details"]
assert C["assessed"] - C["excl_ft"] == C["included"]
n_meta = M.pid.nunique(); n_qual = C["included"] - n_meta

fig, ax = plt.subplots(figsize=(7.2, 7.6)); ax.set_xlim(0, 150); ax.set_ylim(0, 160); ax.axis("off")

def node(x, y, w, h, title, lines, color):
    rbox(ax, x, y, w, h, color, rounding=0.8)
    text(ax, x + 2.5, y + h - 3.2, title, size=8.4, bold=True, ha="left", va="top")
    if lines: text(ax, x + 2.5, y + h - 8.0, "\n".join(lines), size=8.1, ha="left", va="top")

def phase(y0, y1, label):
    rbox(ax, 1, y0, 7, y1 - y0, "blue", rounding=0.8)
    ax.text(4.5, (y0 + y1) / 2, label, rotation=90, ha="center", va="center", fontsize=8.6, fontweight="bold", color=BLACK)

rbox(ax, 12, 150, 134, 7.5, "teal", rounding=0.8)
text(ax, 79, 153.8, "Identification of studies via databases", size=9, bold=True)
L, W, R, RW = 12, 64, 84, 62
phase(124, 147, "Identification")
node(L, 126, W, 20, "Records identified from databases", [f"Total records (n = {C['identified']:,})", f"Scopus (n = {C['scopus']:,})", f"Web of Science (n = {C['wos']})"], "lav")
node(R, 126, RW, 20, "Records removed before screening", [f"Duplicate records (n = {C['dup']})", f"Non-English, retracted or conference", f"papers (n = {C['other_removed']})"], "rose")
arrow(ax, L + W, 136, R, 136)
phase(46, 121, "Screening")
node(L, 107, W, 13, "Records screened (title and abstract)", [f"(n = {C['screened']:,})"], "lav")
node(R, 107, RW, 13, "Records excluded", [f"(n = {C['excl_tiab']})"], "rose")
arrow(ax, L + W / 2, 125.8, L + W / 2, 120.2); arrow(ax, L + W, 113.5, R, 113.5)
node(L, 88, W, 13, "Reports sought for retrieval", [f"(n = {C['sought']})"], "lav")
node(R, 88, RW, 13, "Reports not retrieved", [f"Full text unavailable (n = {C['not_retrieved']})"], "rose")
arrow(ax, L + W / 2, 106.8, L + W / 2, 101.2); arrow(ax, L + W, 94.5, R, 94.5)
node(L, 64, W, 13, "Reports assessed for eligibility", [f"Full text (n = {C['assessed']})"], "lav")
node(R, 50, RW, 33, "Reports excluded", [f"(n = {C['excl_ft']})", "Not relevant to the review", f"   objectives (n = {C['excl_relevance']})",
                                              "No statistical or ML prediction", f"   method (n = {C['excl_not_ml']})", "Insufficient methodological", f"   detail (n = {C['excl_details']})"], "rose")
arrow(ax, L + W / 2, 87.8, L + W / 2, 77.2); arrow(ax, L + W, 70.5, R, 70.5)
phase(2, 43, "Included")
node(L, 27, W, 15, "Studies included in the systematic review", [f"(n = {C['included']})"], "sand")
node(L, 2, W, 20, "Studies in the meta-analysis", [f"Paired accuracy correlations (n = {n_meta})", "11,201 estimates in 996 dataset-traits"], "sand")
node(R, 24.5, RW, 20, "Narrative synthesis only", [f"(n = {n_qual}); error, AUC or calibration", "metrics only, values unavailable,", "reviews, software, simulation only"], "grey")
arrow(ax, L + W / 2, 63.8, L + W / 2, 42.2); arrow(ax, L + W / 2, 26.8, L + W / 2, 22.2); arrow(ax, L + W, 34.5, R, 34.5)
save(fig, os.path.join(BASE, "analysis", "figures", "Fig3_PRISMA_flow"))
pd.Series({**C, "n_meta": n_meta, "n_qualitative_only": n_qual}).to_csv(os.path.join(BASE, "analysis", "results", "PRISMA_counts.csv"))
print("ok", n_meta)
