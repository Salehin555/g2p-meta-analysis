"""05_schematics.py — Fig 1 (scope/pipeline), Fig 2 (taxonomy tree), Fig 9 (decision framework) in the house style."""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figstyle import PAL, DARK, setup, save, rbox, text, arrow, BLACK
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
fig, ax = plt.subplots(figsize=(7.4, 3.6)); ax.set_xlim(0, 160); ax.set_ylim(0, 80); ax.axis("off")
rbox(ax, 22, 68, 116, 8, "teal", ls=(0, (4, 2)))
text(ax, 80, 72, "Extra data: environments, pedigree, correlated traits, omics, phenomics (RQ5)", size=8)
W, Y, H = 28, 16, 44; X = [3, 34.5, 66, 97.5, 129]
spec = [("(a) Population", "grey", ["Crops, trees, forages", "Livestock, poultry", "Aquaculture", "Phenotypes in trials", "or on farms"]),
        ("(b) Genotypes", "blue", ["SNP array, GBS,", "sequence", "Quality control", "Imputation", "Coding 0 / 1 / 2"]),
        ("(c) Model", "green", None),
        ("(d) Validation", "sand", None),
        ("(e) Selection", "rose", ["Rank candidates", "Choose parents", "Shorter generation", "interval", r"$\Delta G = i\,r\,\sigma_A / L$"])]
for (title, col, items), x in zip(spec, X):
    rbox(ax, x, Y, W, H, col); text(ax, x + W / 2, Y + H - 4, title, size=8.2, bold=True)
    if items:
        for k, it in enumerate(items): text(ax, x + W / 2, Y + H - 11 - k * 5.6, it, size=7.9)
for (lab, c), k in zip([("GBLUP, kernels", "blue"), ("Bayesian", "sand"), ("Classical ML", "green"), ("Deep learning", "lav")], range(4)):
    chip(ax, X[2] + 2.5, Y + H - 13 - k * 7.4, W - 5, 5.6, lab, c)
for (lab, k) in zip(["Random k-fold", "CV1 / CV2 / CV0", "Forward in time", "Accuracy r, slope,", "top-k% overlap"], range(5)):
    text(ax, X[3] + W / 2, Y + H - 11 - k * 5.6, lab, size=7.9)
for i in range(4): arrow(ax, X[i] + W + 0.3, Y + H / 2, X[i + 1] - 0.3, Y + H / 2)
for x in (X[2] + W / 2, X[3] + W / 2): arrow(ax, x, 68, x, Y + H + 0.2, style="-|>", lw=0.6)
ax.plot([80 - 0, 80], [68, 68], color=BLACK)
brace(ax, X[0], X[1] + W, 12.5, "RQ1: methods, species, traits")
brace(ax, X[2], X[2] + W, 12.5, "RQ2–3: gain vs GBLUP")
brace(ax, X[3], X[3] + W, 12.5, "RQ4: evaluation")
brace(ax, X[4], X[4] + W, 12.5, "RQ6: guidance")
save(fig, os.path.join(FIG, "Fig1_G2P_pipeline"))

# ============================================================ Fig 2 — taxonomy tree
fig, ax = plt.subplots(figsize=(7.4, 4.5)); ax.set_xlim(0, 160); ax.set_ylim(0, 99); ax.axis("off")
rbox(ax, 2, 38, 24, 20, "grey"); text(ax, 14, 48, "Genotype-to-\nphenotype\nprediction\nmethods", size=8.6)
fams = [("Linear mixed models and kernels", "additive; kernels add non-additive effects", "blue",
         ["GBLUP (2008)", "RKHS (2006)", "ssGBLUP (2009)", "Arc-cosine kernel (2019)", "A + D + AA models (2021)"]),
        ("Bayesian shrinkage", "marker-specific variances; sparsity", "sand",
         ["BayesA / BayesB (2001)", "BayesC, BayesCπ (2011)", "Bayesian LASSO (2009)", "BayesR (2012)", "Bayesian ridge (2014)"]),
        ("Classical machine learning", "no genetic model; learned interactions", "green",
         ["Boosting (2010)", "Random forest (2012)", "SVR, kernel ridge (2012)", "Stacking (2021)", "LightGBM, XGBoost (2022)"]),
        ("Deep learning", "non-linear maps; large n or pre-training", "lav",
         ["MLP, RBF network (2012)", "CNN, LCNN (2020)", "Transformer (2021)", "DNNGP, deepGBLUP (2023)", "GNN, hypergraph (2024)"]),
        ("Integrative extensions", "adds data to any family", "rose",
         ["Reaction norm (2014)", "G×E kernels (2016)", "Multi-trait DL (2018)", "Phenomic kernels (2020)", "Structured G/E/G×E DNN (2026)"])]
ys = [79, 61, 43, 25, 7]; hb = 15
ax.plot([26, 31], [48, 48], color=BLACK, lw=0.8); ax.plot([31, 31], [ys[-1] + hb / 2, ys[0] + hb / 2], color=BLACK, lw=0.8)
for (t, a, col, ex), y in zip(fams, ys):
    arrow(ax, 31, y + hb / 2, 36, y + hb / 2, lw=0.8)
    rbox(ax, 36, y, 46, hb, col, ls="-" if col != "rose" else (0, (4, 2)))
    text(ax, 59, y + hb - 4.5, t, size=8.2, bold=True); text(ax, 59, y + 4.3, a, size=7.3, italic=True)
    ax.plot([82, 86], [y + hb / 2] * 2, color=BLACK, lw=0.7)
    rbox(ax, 86, y, 72, hb, col, fill="white")
    for k, e in enumerate(ex):
        cx = 88.5 + (k % 2) * 33.5; cy = y + hb - 3.4 - (k // 2) * 4.2
        text(ax, cx, cy, "• " + e, size=7.5, ha="left")
text(ax, 59, 97, "Family and main assumption", size=8, italic=True); text(ax, 122, 97, "Representative methods (year first used for genomic prediction)", size=8, italic=True)
save(fig, os.path.join(FIG, "Fig2_method_taxonomy"))

# ============================================================ Fig 9 — decision framework
fig, ax = plt.subplots(figsize=(7.4, 6.6)); ax.set_xlim(0, 160); ax.set_ylim(0, 150); ax.axis("off")
text(ax, 104, 146, "Recommended action", size=8.5, bold=True); text(ax, 148, 146, "Certainty", size=8.5, bold=True)
rbox(ax, 12, 136, 62, 8.5, "grey", rounding=1.8); text(ax, 43, 140.2, "Markers on a training population", size=8.4, bold=True)
rbox(ax, 12, 119, 62, 11, "teal"); text(ax, 43, 124.5, "Fit GBLUP, or ssGBLUP when non-genotyped\nrelatives have phenotypes", size=8.2)
text(ax, 148, 124.5, "High", size=8.3); arrow(ax, 43, 135.8, 43, 130.2)
Q = [(97, "Q1. Is a major QTL known or suspected?\n(e.g. disease resistance, DGAT1-type traits)", "sand",
      "Add BayesB, BayesC or BayesR;\nexpect a gain for that trait only", "Low"),
     (75, "Q2. Is non-additive variance likely?\n(selfing crops, hybrids, clones, sparse markers)", "blue",
      "Add a Gaussian or arc-cosine kernel,\nor an A + D (+ AA) mixed model", "Moderate"),
     (53, "Q3. Are multi-environment trials, weather\ndata or cheap correlated traits available?", "rose",
      "Add G×E kernels, reaction norms,\nmulti-trait or phenomic information", "Moderate"),
     (31, "Q4. Is n very large and are the inputs\nstructured (weather series, images)?", "lav",
      "Test DL or hybrid DL + GBLUP\nagainst a tuned kernel (Section 5.2)", "Low")]
prev = 119
for y, q, col, a, cert in Q:
    rbox(ax, 12, y, 62, 13, "teal"); text(ax, 43, y + 6.5, q, size=8.1)
    arrow(ax, 43, prev - 0.2, 43, y + 13.2); text(ax, 45.5, (prev + y + 13) / 2, "No" if prev != 119 else "", size=7.6, italic=True, ha="left")
    rbox(ax, 82, y, 50, 13, col); text(ax, 107, y + 6.5, a, size=8.1)
    arrow(ax, 74.2, y + 6.5, 81.8, y + 6.5); text(ax, 78, y + 8.6, "Yes", size=7.6, italic=True)
    text(ax, 148, y + 6.5, cert, size=8.3)
    prev = y
rbox(ax, 12, 9, 62, 13, "green", rounding=1.8)
text(ax, 43, 15.5, "Keep the GBLUP or kernel model:\ngeneric ML and DL add no accuracy on average", size=8.1)
arrow(ax, 43, 30.8, 43, 22.2); text(ax, 45.5, 26.5, "No", size=7.6, italic=True, ha="left")
text(ax, 148, 15.5, "Low", size=8.3)
text(ax, 80, 2.5, "Every path: symmetric tuning, leakage control, and structured or forward validation.", size=7.9, italic=True)
save(fig, os.path.join(FIG, "Fig9_decision_framework"))
print("ok")
