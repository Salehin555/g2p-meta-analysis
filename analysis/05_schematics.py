"""05_schematics.py — Fig 1 (scope/pipeline), Fig 2 (taxonomy tree), Fig 9 (decision framework) in the house style."""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figstyle import PAL, DARK, setup, save, rbox, text, arrow, BLACK
import icons
setup()
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, "analysis", "figures")

def brace(ax, x1, x2, y, label, h=1.6):
    ax.plot([x1, x1, x2, x2], [y + h, y, y, y + h], color=BLACK, lw=0.7)
    ax.plot([(x1 + x2) / 2] * 2, [y, y - h * 0.8], color=BLACK, lw=0.7)
    text(ax, (x1 + x2) / 2, y - h * 0.8 - 2.2, label, size=8, italic=True)

def chip(ax, x, y, w, h, s, color, size=7.6):
    rbox(ax, x, y, w, h, color, lw=0.7, rounding=0.4); text(ax, x + w / 2, y + h / 2, s, size=size)

# ============================================================ Fig 1 — scope of the review
fig, ax = plt.subplots(figsize=(7.4, 4.05)); ax.set_xlim(0, 160); ax.set_ylim(0, 90); ax.axis("off")
rbox(ax, 22, 78, 116, 8, "teal", ls=(0, (4, 2)), fill="white", lw=1.1)
text(ax, 80, 82, "Extra data: environments, pedigree, correlated traits, omics, phenomics (RQ5)", size=8)
W, Y, H = 28, 16, 54; X = [3, 34.5, 66, 97.5, 129]
# white boxes with coloured borders; items sit in pale chips of the box colour
spec = [("(a) Population", "grey", ["Crops, trees, forages", "Livestock, poultry", "Aquaculture", "Phenotypes in trials\nor on farms"]),
        ("(b) Genotypes", "blue", ["SNP array, GBS,\nsequence", "Quality control", "Imputation", "Coding 0 / 1 / 2"]),
        ("(c) Model", "green", None),
        ("(d) Validation", "sand", ["Random k-fold", "CV1 / CV2 / CV0", "Forward in time", "Accuracy r, slope,\ntop-k% overlap"]),
        ("(e) Selection", "rose", ["Rank candidates", "Choose parents", "Shorter generation\ninterval", r"$\Delta G = i\,r\,\sigma_A / L$"])]
CH1, CH2, GAP = 5.6, 9.0, 1.7
for (title, col, items), x in zip(spec, X):
    rbox(ax, x, Y, W, H, col, fill="white", lw=1.3); text(ax, x + W / 2, Y + H - 4, title, size=8.2, bold=True)
    if items:
        hs = [CH2 if "\n" in it else CH1 for it in items]
        top = Y + H - (18.5 if col in ("grey", "blue") else (H - sum(hs) - GAP * 3) / 2 - 1.5)
        for it, h in zip(items, hs):
            chip(ax, x + 1.5, top - h, W - 3, h, it, col, size=7.3); top -= h + GAP
# icons: (a) crops, livestock and fish; (b) DNA and genotyping array
iy = Y + H - 12
icons.wheat(ax, X[0] + 3.6, iy, 7.5); icons.rice(ax, X[0] + 8.8, iy, 7.5)
icons.cow(ax, X[0] + 15.4, iy, 7.0); icons.fish(ax, X[0] + 24.8, iy, 5.6)
icons.dna(ax, X[1] + 9.5, iy, 7.5); icons.snp_chip(ax, X[1] + 18.5, iy, 6.5)
mtop = Y + H - (H - 4 * CH1 - 3 * GAP) / 2 - 1.5
for (lab, c), k in zip([("GBLUP, kernels", "blue"), ("Bayesian", "sand"), ("Classical ML", "green"), ("Deep learning", "lav")], range(4)):
    chip(ax, X[2] + 1.5, mtop - CH1 - k * (CH1 + GAP), W - 3, CH1, lab, c, size=7.3)
for i in range(4): arrow(ax, X[i] + W + 0.3, Y + H / 2, X[i + 1] - 0.3, Y + H / 2)
for x in (X[2] + W / 2, X[3] + W / 2): arrow(ax, x, 78, x, Y + H + 0.2, style="-|>", lw=0.6)
brace(ax, X[0], X[1] + W, 12.5, "RQ1: methods, species, traits")
brace(ax, X[2], X[2] + W, 12.5, "RQ2–3: gain vs GBLUP")
brace(ax, X[3], X[3] + W, 12.5, "RQ4: evaluation")
brace(ax, X[4], X[4] + W, 12.5, "RQ6: guidance")
save(fig, os.path.join(FIG, "Fig1_G2P_pipeline"))

# ============================================================ Fig 2 — taxonomy tree
fig, ax = plt.subplots(figsize=(7.6, 4.5)); ax.set_xlim(0, 170); ax.set_ylim(0, 99); ax.axis("off")
rbox(ax, 2, 38, 24, 20, "grey"); text(ax, 14, 48, "Genotype-to-\nphenotype\nprediction\nmethods", size=8.6)
fams = [("Linear mixed models and kernels", "additive; kernels add non-additive effects", "blue",
         ["GBLUP (2008)", "RKHS (2006)", "ssGBLUP (2009)", "Arc-cosine kernel (2019)", "A + D + AA models (2014)"]),
        ("Bayesian shrinkage", "heavy-tailed or sparse priors on markers", "sand",
         ["BayesA / BayesB (2001)", "BayesR (2012)", "BayesC (2010)", "BayesCπ (2011)", "Bayesian LASSO (2009)", "Bayesian ridge (2010)"]),
        ("Classical machine learning", "no genetic model; learned interactions", "green",
         ["SVR (2009)", "Boosting (2010)", "Random forest (2011)", "Stacking (2021)", "LightGBM (2021)"]),
        ("Deep learning", r"non-linear maps; large $n$ or pre-training", "lav",
         ["RBF network (2010)", "MLP (2011)", "CNN (2018), LCNN (2020)", "Transformer (2021)", "DNNGP, deepGBLUP (2023)", "GNN, hypergraph (2024)"]),
        ("Integrative extensions", "adds data to any family", "rose",
         ["Reaction norm (2014)", "G×E kernels (2016)", "Phenomic prediction (2018)", "Multi-trait DL (2018)", "Structured G/E/G×E DNN (2026)"])]
ys = [79, 61, 43, 25, 7]; hb = 15
ax.plot([26, 31], [48, 48], color=BLACK, lw=0.8); ax.plot([31, 31], [ys[-1] + hb / 2, ys[0] + hb / 2], color=BLACK, lw=0.8)
for (t, a, col, ex), y in zip(fams, ys):
    arrow(ax, 31, y + hb / 2, 36, y + hb / 2, lw=0.8)
    rbox(ax, 36, y, 51, hb, col, ls="-" if col != "rose" else (0, (4, 2)))
    text(ax, 61.5, y + hb - 4.5, t, size=8.2, bold=True); text(ax, 61.5, y + 4.3, a, size=7.3, italic=True)
    ax.plot([87, 91], [y + hb / 2] * 2, color=BLACK, lw=0.7)
    rbox(ax, 91, y, 77, hb, col, fill="white")
    for k, e in enumerate(ex):
        cx = 93.5 + (k % 2) * 39.5; cy = y + hb - 3.4 - (k // 2) * 4.2
        text(ax, cx, cy, "• " + e, size=7.5, ha="left")
text(ax, 61.5, 97, "Family and main assumption", size=8, italic=True); text(ax, 129.5, 97, "Representative methods (year of an early use in genomic prediction)", size=8, italic=True)
save(fig, os.path.join(FIG, "Fig2_method_taxonomy"))

# ============================================================ Fig 9 — decision framework
def pill(ax, x, y, s, col, w=6.4, h=3.6, size=7.4):
    rbox(ax, x - w / 2, y - h / 2, w, h, col, lw=0.7, rounding=1.6, z=4); ax.text(x, y, s, ha="center", va="center", fontsize=size, color=BLACK, zorder=5)

def tag(ax, x, y, s, col):
    rbox(ax, x, y, 7.2, 4.2, col, lw=0.9, rounding=0.8, edge=DARK[col], z=6)
    ax.text(x + 3.6, y + 2.1, s, ha="center", va="center", fontsize=7.4, fontweight="bold", color=BLACK, zorder=7)

def certainty(ax, x, y, lo, hi, label):
    """GRADE-style circles: lo filled, lo..hi lightly filled (range), rest empty."""
    for k in range(4):
        cx = x - 5.4 + k * 3.6
        if k < lo: fc, ec = DARK["teal"], DARK["teal"]
        elif k < hi: fc, ec = PAL["teal"][0], DARK["teal"]
        else: fc, ec = "white", "#b8b8ae"
        ax.add_patch(plt.Circle((cx, y + 2.2), 1.25, fc=fc, ec=ec, lw=0.8, zorder=4))
    text(ax, x, y - 2.4, label, size=7.6)

fig, ax = plt.subplots(figsize=(7.4, 6.9)); ax.set_xlim(0, 160); ax.set_ylim(0, 150); ax.axis("off")
L, LW = 6, 66; C = L + LW / 2; AX, AW = 82, 52; CX = 148
text(ax, AX + AW / 2, 146.5, "Recommended action", size=8.6, bold=True); text(ax, CX, 146.5, "Certainty", size=8.6, bold=True)
# start
rbox(ax, L, 135, LW, 9.5, "grey", fill="white", lw=1.3, rounding=1.8)
icons.dna(ax, L + 5, 139.75, 7.0); icons.snp_chip(ax, L + 11.5, 139.75, 5.6)
text(ax, C + 6.5, 139.75, "Markers on a training population", size=8.5, bold=True)
# step 0: GBLUP
rbox(ax, L, 117.5, LW, 12, "teal", fill="white", lw=1.3)
chip(ax, L + 2, 119.3, LW - 4, 8.4, "Fit GBLUP, or ssGBLUP when non-genotyped\nrelatives have phenotypes", "teal", size=8.0)
tag(ax, L + LW - 8.2, 127.6, "R1", "teal")
certainty(ax, CX, 121.5, 3, 3, "Moderate"); arrow(ax, C, 134.8, C, 129.7)
Q = [(95, "Q1", "Are multi-environment trials, weather data\nor cheap correlated traits available?", "rose",
      "Add G×E kernels, reaction norms,\nmulti-trait or phenomic information", "R4", (1, 3, "Very low to moderate")),
     (73, "Q2", "Is non-additive variance likely?\n(selfing crops, hybrids, clones)", "blue",
      "Add a Gaussian or arc-cosine kernel,\nor an A + D (+ AA) mixed model", "R2", (3, 3, "Moderate")),
     (51, "Q3", "Is a major QTL known or suspected?\n(e.g. disease resistance, DGAT1-type traits)", "sand",
      "Add BayesB, BayesC or BayesR;\nexpect a gain for that trait only", "R3", (1, 1, "Very low")),
     (29, "Q4", "Are structured inputs available?\n(weather series, images, sequences)", "lav",
      "Test DL or hybrid DL + GBLUP\nagainst a tuned kernel (Section 5.2)", "R5", (1, 1, "Very low"))]
prev = 117.5; HQ = 14
for i, (y, qn, q, col, a, rt, (lo, hi, cl)) in enumerate(Q):
    rbox(ax, L, y, LW, HQ, "teal", fill="white", lw=1.3)
    ax.add_patch(plt.Circle((L + 5.5, y + HQ / 2), 3.4, fc=PAL[col][0], ec=DARK[col], lw=1.0, zorder=4))
    ax.text(L + 5.5, y + HQ / 2, qn, ha="center", va="center", fontsize=7.8, fontweight="bold", zorder=5)
    text(ax, C + 4.5, y + HQ / 2, q, size=8.0)
    arrow(ax, C, prev - 0.2, C, y + HQ + 0.2)
    if i > 0: pill(ax, C + 5.5, (prev + y + HQ) / 2, "No", "rose")
    rbox(ax, AX, y, AW, HQ, col, fill="white", lw=1.3)
    chip(ax, AX + 2, y + 1.8, AW - 4, HQ - 3.6, a, col, size=8.0)
    tag(ax, AX + AW - 8.2, y + HQ - 2.1, rt, col)
    arrow(ax, L + LW + 0.2, y + HQ / 2, AX - 0.2, y + HQ / 2); pill(ax, (L + LW + AX) / 2, y + HQ / 2 + 3.6, "Yes", "green")
    certainty(ax, CX, y + HQ / 2 - 1.2, lo, hi, cl)
    if i < len(Q) - 1:
        ax.annotate("", xy=(C + 22, y - 7.4), xytext=(AX + 12, y - 0.2),
                    arrowprops=dict(arrowstyle="-|>", color="#6f6f66", lw=0.7, ls=(0, (3, 2)), mutation_scale=7))
        text(ax, AX + 13.5, y - 4.2, "then continue", size=7.3, ha="left")
    prev = y
rbox(ax, L, 8.5, LW, 13, "green", fill="white", lw=1.3, rounding=1.8)
chip(ax, L + 2, 10.3, LW - 4, 9.4, "Keep the GBLUP or kernel model:\ngeneric ML and DL add no accuracy on average", "green", size=8.0)
tag(ax, L + LW - 8.2, 19.4, "R5", "green")
arrow(ax, C, 28.8, C, 21.7); pill(ax, C + 5.5, 25.2, "No", "rose")
certainty(ax, CX, 14.0, 2, 2, "Low")
rbox(ax, 10, 0.6, 140, 5.4, "teal", fill="white", lw=1.0, ls=(0, (4, 2)))
text(ax, 80, 3.3, "Every path: symmetric tuning, leakage control, and structured or forward validation (Section 5.2)", size=7.9)
save(fig, os.path.join(FIG, "Fig9_decision_framework"))
print("ok")
