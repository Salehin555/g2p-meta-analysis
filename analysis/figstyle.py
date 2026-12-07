"""figstyle.py — shared figure style for the G2P review.
Muted pastel palette (pale fill + mid-tone edge), black Times New Roman text, thin black axes, light grid."""
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# (pale fill, mid-tone edge) pairs
PAL = {
    "blue":  ("#e3edf6", "#7c9cbf"),
    "green": ("#e5f0e0", "#86a97c"),
    "sand":  ("#f5ecdc", "#c2a06a"),
    "lav":   ("#ede7f3", "#9a88b6"),
    "rose":  ("#f6e3e1", "#c18a84"),
    "teal":  ("#eaf3f2", "#7faaa5"),
    "grey":  ("#f2f2ee", "#9e9e8e"),
}
# darker variants for thin lines / markers that must read on white
DARK = {"blue": "#5b7ea6", "green": "#6a8f5f", "sand": "#a8844b", "lav": "#7d6aa0", "rose": "#a76c66", "teal": "#5f9a92", "grey": "#7d7d6f"}
FAMILY = {"Additive LMM variant": "grey", "Kernel/non-additive LMM": "blue", "Bayesian": "sand", "Classical ML": "green",
          "Deep learning": "lav", "Integrative": "rose", "All ML + DL (non-linear learners)": "teal", "All ML + DL": "teal"}
BLACK, AXIS, GRID = "#000000", "#444444", "#e0e0e0"

def setup():
    plt.rcParams.update({
        "font.family": "Times New Roman", "font.size": 9,
        "mathtext.fontset": "custom", "mathtext.rm": "Times New Roman", "mathtext.it": "Times New Roman:italic",
        "mathtext.bf": "Times New Roman:bold", "mathtext.sf": "Times New Roman", "mathtext.default": "it",
        "text.color": BLACK, "axes.labelcolor": BLACK, "xtick.color": BLACK, "ytick.color": BLACK,
        "axes.edgecolor": BLACK, "axes.linewidth": 0.7, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 3, "ytick.major.size": 3, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "legend.frameon": False, "legend.fontsize": 8, "axes.titlesize": 9, "axes.labelsize": 9,
        "savefig.bbox": "tight", "pdf.fonttype": 42, "ps.fonttype": 42,
    })

def save(fig, path_noext):
    fig.savefig(path_noext + ".pdf"); fig.savefig(path_noext + ".png", dpi=300); plt.close(fig)

def rbox(ax, x, y, w, h, color="blue", lw=0.9, rounding=0.6, fill=None, edge=None, ls="-", z=1):
    f, e = PAL[color]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rounding}", lw=lw,
                                fc=fill or f, ec=edge or e, ls=ls, zorder=z))

def text(ax, x, y, s, size=8.5, bold=False, italic=False, ha="center", va="center", **kw):
    ax.text(x, y, s, fontsize=size, fontweight="bold" if bold else "normal", style="italic" if italic else "normal",
            ha=ha, va=va, color=BLACK, linespacing=1.25, **kw)

def arrow(ax, x1, y1, x2, y2, lw=0.8, color=BLACK, style="-|>", ms=7):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color, lw=lw, mutation_scale=ms, shrinkA=0, shrinkB=0))
