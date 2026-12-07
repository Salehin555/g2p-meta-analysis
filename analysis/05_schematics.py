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
fig, ax = plt.subplots(figsize=(7.4, 6.6)); ax.set_xlim(0, 160); ax.set_ylim(0, 150); ax.axis("off")
L, LW = 8, 68; C = L + LW / 2; AX, AW = 84, 50
text(ax, AX + AW / 2, 146, "Recommended action", size=8.5, bold=True); text(ax, 149, 146, "Certainty", size=8.5, bold=True)
rbox(ax, L, 136, LW, 8.5, "grey", rounding=1.8); text(ax, C, 140.2, "Markers on a training population", size=8.4, bold=True)
rbox(ax, L, 119, LW, 11, "teal"); text(ax, C, 124.5, "Fit GBLUP, or ssGBLUP when non-genotyped\nrelatives have phenotypes", size=8.2)
text(ax, 149, 124.5, "Moderate", size=8.3); arrow(ax, C, 135.8, C, 130.2)
Q = [(97, "Q1. Are multi-environment trials, weather\ndata or cheap correlated traits available?", "rose",
      "Add G×E kernels, reaction norms,\nmulti-trait or phenomic information", "Very low to\nmoderate"),
     (75, "Q2. Is non-additive variance likely?\n(selfing crops, hybrids, clones)", "blue",
      "Add a Gaussian or arc-cosine kernel,\nor an A + D (+ AA) mixed model", "Moderate"),
     (53, "Q3. Is a major QTL known or suspected?\n(e.g. disease resistance, DGAT1-type traits)", "sand",
      "Add BayesB, BayesC or BayesR;\nexpect a gain for that trait only", "Very low"),
     (31, "Q4. Are structured inputs available?\n(weather series, images, sequences)", "lav",
      "Test DL or hybrid DL + GBLUP\nagainst a tuned kernel (Section 5.2)", "Very low")]
prev = 119
for i, (y, q, col, a, cert) in enumerate(Q):
    rbox(ax, L, y, LW, 13, "teal"); text(ax, C, y + 6.5, q, size=8.1)
    arrow(ax, C, prev - 0.2, C, y + 13.2); text(ax, C + 2.5, (prev + y + 13) / 2, "No" if prev != 119 else "", size=7.6, italic=True, ha="left")
    rbox(ax, AX, y, AW, 13, col); text(ax, AX + AW / 2, y + 6.5, a, size=8.1)
    arrow(ax, L + LW + 0.2, y + 6.5, AX - 0.2, y + 6.5); text(ax, (L + LW + AX) / 2, y + 8.6, "Yes", size=7.6, italic=True)
    text(ax, 149, y + 6.5, cert, size=8.3)
    if i < len(Q) - 1:
        ax.annotate("", xy=(C + 20, y - 8.8), xytext=(AX + 12, y - 0.2),
                    arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=0.6, ls=(0, (3, 2)), mutation_scale=7))
        text(ax, AX + 13, y - 4.6, "then continue", size=7.2, italic=True, ha="left")
    prev = y
rbox(ax, L, 9, LW, 13, "green", rounding=1.8)
text(ax, C, 15.5, "Keep the GBLUP or kernel model:\ngeneric ML and DL add no accuracy on average", size=8.1)
arrow(ax, C, 30.8, C, 22.2); text(ax, C + 2.5, 26.5, "No", size=7.6, italic=True, ha="left")
text(ax, 149, 15.5, "Low", size=8.3)
text(ax, 80, 2.5, "Every path: symmetric tuning, leakage control, and structured or forward validation.", size=7.9, italic=True)
save(fig, os.path.join(FIG, "Fig9_decision_framework"))
print("ok")
