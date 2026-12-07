"""04_prisma.py — PRISMA 2020 flow diagram (Fig 3) in the house style (lavender flow, rose exclusions, sand inclusions,
pale-blue phase labels, black Times New Roman text). Counts from the authors' screening; n in meta-analysis from the data."""
import os, sys
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figstyle import setup, save, rbox, text, arrow, BLACK, DARK
import icons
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
TH, CH, CH2, G = 9.0, 5.0, 8.4, 1.4          # title row, chip heights, gap

def node_h(items):
    return TH + sum((CH2 if "\n" in s else CH) + G for s, _ in items) + (0.4 if items else 1.0)

def node(x, top, w, title, n, items, color, icon=None):
    """white box with coloured border, bold title, n pill, items in pale chips (label left, count right)."""
    h = node_h(items); y = top - h
    rbox(ax, x, y, w, h, color, fill="white", lw=1.3, rounding=0.9)
    tx = x + 2.5
    if icon: icon(ax, x + 4.2, top - 4.6, 5.6); tx = x + 8.2
    text(ax, tx, top - 4.6, title, size=8.3, bold=True, ha="left")
    pw = 6.2 + 1.45 * len(f"{n:,}")
    rbox(ax, x + w - pw - 2, top - 7.2, pw, 5.2, color, lw=0.9, rounding=2.2, edge=DARK[color], z=3)
    ax.text(x + w - 2 - pw / 2, top - 4.6, f"n = {n:,}", ha="center", va="center", fontsize=8, fontweight="bold", zorder=4)
    cy = top - TH
    for s, c in items:
        hh = CH2 if "\n" in s else CH
        rbox(ax, x + 2, cy - hh, w - 4, hh, color, lw=0.6, rounding=0.5, z=2)
        text(ax, x + 3.6, cy - hh / 2, s, size=7.7, ha="left")
        if c is not None: ax.text(x + w - 3.6, cy - hh / 2, c, ha="right", va="center", fontsize=7.7, zorder=4)
        cy -= hh + G
    return y, h

def phase(y0, y1, label):
    rbox(ax, 1, y0, 7, y1 - y0, "blue", fill="white", lw=1.3, rounding=0.9)
    ax.text(4.5, (y0 + y1) / 2, label, rotation=90, ha="center", va="center", fontsize=8.6, fontweight="bold", color=BLACK)

rbox(ax, 12, 150, 134, 7.5, "teal", fill="white", lw=1.3, rounding=0.9)
text(ax, 79, 153.8, "Identification of studies via databases", size=9, bold=True)
L, W, R, RW = 12, 64, 84, 62
mid = lambda y, h: y + h / 2
y1, h1 = node(L, 146, W, "Records identified", C["identified"], [("Scopus", f"{C['scopus']:,}"), ("Web of Science", f"{C['wos']}")], "lav", icon=icons.database)
y2, h2 = node(R, 146, RW, "Removed before screening", C["removed"], [("Duplicate records", f"{C['dup']}"), ("Non-English, retracted or\nconference papers", f"{C['other_removed']}")], "rose")
arrow(ax, L + W, mid(y1, h1), R, mid(y1, h1))
y3, h3 = node(L, 116, W, "Records screened", C["screened"], [("Title and abstract", None)], "lav")
y4, h4 = node(R, 116, RW, "Records excluded", C["excl_tiab"], [("Outside the eligibility criteria", None)], "rose")
arrow(ax, L + W / 2, y1 - 0.2, L + W / 2, 116.2); arrow(ax, L + W, mid(y3, h3), R, mid(y3, h3))
y5, h5 = node(L, 97, W, "Reports sought for retrieval", C["sought"], [], "lav")
y6, h6 = node(R, 97, RW, "Reports not retrieved", C["not_retrieved"], [("Full text unavailable", None)], "rose")
arrow(ax, L + W / 2, y3 - 0.2, L + W / 2, 97.2); arrow(ax, L + W, mid(y5, h5), R, mid(y5, h5))
y7, h7 = node(L, 78, W, "Reports assessed for eligibility", C["assessed"], [("Full text", None)], "lav")
y8, h8 = node(R, 78, RW, "Reports excluded", C["excl_ft"], [("Not relevant to the review objectives", f"{C['excl_relevance']}"),
                                                          ("No statistical or ML prediction method", f"{C['excl_not_ml']}"),
                                                          ("Insufficient methodological detail", f"{C['excl_details']}")], "rose")
arrow(ax, L + W / 2, y5 - 0.2, L + W / 2, 78.2); arrow(ax, L + W, mid(y7, h7), R, mid(y7, h7))
y9, h9 = node(L, 43, W, "Included in the systematic review", C["included"], [], "sand")
y10, h10 = node(L, 26, W, "Included in the meta-analysis", n_meta, [("Paired accuracy estimates", "11,201"), ("Dataset-traits", "996")], "sand")
y11, h11 = node(R, 43, RW, "Narrative synthesis only", n_qual, [("Error, AUC or calibration metrics only", None),
                                                           ("Values unavailable; reviews, software\nor simulation only", None)], "grey")
arrow(ax, L + W / 2, y7 - 0.2, L + W / 2, 43.2); arrow(ax, L + W / 2, y9 - 0.2, L + W / 2, 26.2); arrow(ax, L + W, mid(y9, h9), R, mid(y9, h9))
phase(min(y1, y2) - 0.5, 146.5, "Identification")
phase(min(y7, y8) - 0.5, 116.5, "Screening")
phase(y10 - 0.5, 43.5, "Included")
save(fig, os.path.join(BASE, "analysis", "figures", "Fig3_PRISMA_flow"))
pd.Series({**C, "n_meta": n_meta, "n_qualitative_only": n_qual}).to_csv(os.path.join(BASE, "analysis", "results", "PRISMA_counts.csv"))
print("ok", n_meta)
