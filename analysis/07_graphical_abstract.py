"""07_graphical_abstract.py — graphical abstract in the house style (vector icons, no external images).
Values are the pooled estimates reported in the manuscript (Table 12, sensitivity table)."""
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figstyle import PAL, DARK, setup, save, rbox, text, arrow, BLACK, GRID
import icons
setup()
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(BASE, "analysis", "figures")

fig, ax = plt.subplots(figsize=(7.6, 3.3)); fig.subplots_adjust(0, 0, 1, 1)
ax.set_xlim(0, 200); ax.set_ylim(0, 88); ax.axis("off")
text(ax, 100, 83, "Do machine learning and deep learning beat GBLUP for genomic prediction?", size=10.5, bold=True)

# ---------------- panel 1: evidence base
P1, P2, P3, Y0, H = (3, 50), (56.5, 138), (144.5, 197), 5, 69
rbox(ax, P1[0], Y0, P1[1] - P1[0], H, "grey")
text(ax, sum(P1) / 2, Y0 + H - 5, "Evidence base", size=9.2, bold=True)
iy = Y0 + H - 16
icons.wheat(ax, 8.5, iy, 9); icons.rice(ax, 15, iy, 9); icons.cow(ax, 25, iy, 8.5)
icons.fish(ax, 36, iy, 7); icons.dna(ax, 45, iy, 9)
for k, s in enumerate(["PRISMA 2020 systematic review", "192 studies, 2010–2026", "Plants and animals",
                       "11,201 paired differences", "Three-level meta-analysis",
                       "Fairness audit of 181 studies"]):
    text(ax, sum(P1) / 2, Y0 + H - 28 - k * 6.3, s, size=8.2)

# ---------------- panel 2: key findings (mini forest)
rbox(ax, P2[0], Y0, P2[1] - P2[0], H, "blue")
text(ax, sum(P2) / 2, Y0 + H - 5, r"Pooled gain over GBLUP ($\Delta$z, 95% CI)", size=9.2, bold=True)
rows = [("ML and DL", 0.006, -0.010, 0.023, "teal", "Low"),
        ("Kernel / non-additive", 0.042, 0.015, 0.069, "blue", "Moderate"),
        ("Best method only*", 0.092, 0.068, 0.117, "grey", "Not graded"),
        (r"G$\times$E modeling", 0.149, 0.065, 0.234, "rose", "Moderate"),
        ("Multi-trait", 0.139, 0.007, 0.270, "rose", "Low"),
        ("Environmental covariates", 0.296, 0.029, 0.564, "rose", "Very low")]
x0, x1 = ax.transData.transform((P2[0] + 29.5, 0))[0], ax.transData.transform((P2[1] - 17, 0))[0]
yb, yt = ax.transData.transform((0, Y0 + 13))[1], ax.transData.transform((0, Y0 + H - 11))[1]
W, Hf = fig.bbox.width, fig.bbox.height
ia = fig.add_axes([x0 / W, yb / Hf, (x1 - x0) / W, (yt - yb) / Hf])
ia.set_facecolor("none"); ia.set_xlim(-0.06, 0.58); ia.set_ylim(len(rows) - 0.4, -0.7)
ia.axvline(0, color=BLACK, lw=0.6); ia.grid(axis="y", visible=False)
for i, (lab, m, lo, hi, c, cert) in enumerate(rows):
    y = i + (0.35 if i >= 3 else 0)
    ia.plot([lo, hi], [y, y], color=DARK[c], lw=2.6, solid_capstyle="butt")
    ia.plot(m, y, "D", ms=4.2, mfc=PAL[c][0], mec=DARK[c], mew=0.8)
    ia.text(-0.08, y, lab, ha="right", va="center", fontsize=7.8)
    ia.text(0.60, y, cert, ha="left", va="center", fontsize=7.4, color="#333333")
ia.axhline(2.68, color=GRID, lw=0.8)
ia.text(0.60, -0.62, "Certainty", ha="left", va="center", fontsize=7.4, fontweight="bold")
ia.set_xticks([0, 0.2, 0.4]); ia.set_xticklabels(["0", "0.2", "0.4"], fontsize=7.4); ia.set_yticks([])
ia.tick_params(axis="x", length=2.5, pad=1.5)
for s in ("left", "top", "right"): ia.spines[s].set_visible(False)
text(ax, sum(P2) / 2, Y0 + 3.6, "*Best method per dataset only: effect of selective reporting", size=7.2)

# ---------------- panel 3: recommendations
rbox(ax, P3[0], Y0, P3[1] - P3[0], H, "green")
text(ax, sum(P3) / 2, Y0 + H - 5, "Recommendations", size=9.2, bold=True)
recs = [["Keep GBLUP as the default", "and the reference"],
        [r"Add G$\times$E, multi-trait and", "environmental data first"],
        ["Add a kernel model when", "non-additive variance is likely"],
        ["Test DL last, against a", "tuned kernel model"],
        ["Report all methods; use", "structured validation"]]
for k, lines in enumerate(recs):
    y = Y0 + H - 15 - k * 11.6
    ax.add_patch(plt.Circle((P3[0] + 5.2, y), 2.6, fc=PAL["green"][1], ec="none", zorder=3,
                            transform=ax.transData))
    ax.text(P3[0] + 5.2, y - 0.1, str(k + 1), ha="center", va="center", fontsize=7.8, color="white",
            fontweight="bold", zorder=4)
    for j, s in enumerate(lines):
        text(ax, P3[0] + 9.5, y + 2.4 - j * 4.6, s, size=8.0, ha="left")

for a, b in ((P1[1], P2[0]), (P2[1], P3[0])):
    arrow(ax, a + 0.8, Y0 + H / 2, b - 0.8, Y0 + H / 2, lw=1.0, ms=9)

save(fig, os.path.join(FIG, "Graphical_Abstract"))
print("ok")
