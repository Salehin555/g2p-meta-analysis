"""icons.py — small vector icons drawn with matplotlib (no external images, no licence issues).
Each icon is drawn in a unit box and placed with its centre at (cx, cy) and height s in data units.
The x scale is corrected for the axes aspect so icons are not stretched."""
import numpy as np
from matplotlib.patches import Polygon, Ellipse, Circle, FancyBboxPatch, PathPatch
from matplotlib.path import Path
from figstyle import PAL, DARK

def _k(ax):
    """x data units per y data unit for a visually square shape."""
    fig = ax.figure; pos = ax.get_position()
    w_in, h_in = pos.width * fig.get_figwidth(), pos.height * fig.get_figheight()
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    return ((x1 - x0) / w_in) / ((y1 - y0) / h_in)

class _T:
    """map unit-box coordinates (u, v), v up, centred at (0.5, 0.5), to data coordinates."""
    def __init__(self, ax, cx, cy, s):
        self.ax, self.cx, self.cy, self.s, self.k = ax, cx, cy, s, _k(ax)
    def __call__(self, u, v):
        u, v = np.asarray(u, float), np.asarray(v, float)
        return self.cx + (u - 0.5) * self.s * self.k, self.cy + (v - 0.5) * self.s
    def pts(self, P):
        P = np.asarray(P, float); x, y = self(P[:, 0], P[:, 1]); return np.column_stack([x, y])
    def ell(self, u, v, w, h, ang, **kw):
        x, y = self(u, v)
        # rotate in unit space, then build polygon so the aspect correction stays exact
        t = np.linspace(0, 2 * np.pi, 40); a = np.deg2rad(ang)
        uu = u + (w / 2) * np.cos(t) * np.cos(a) - (h / 2) * np.sin(t) * np.sin(a)
        vv = v + (w / 2) * np.cos(t) * np.sin(a) + (h / 2) * np.sin(t) * np.cos(a)
        self.ax.add_patch(Polygon(self.pts(np.column_stack([uu, vv])), closed=True, **kw))
    def line(self, U, V, **kw):
        x, y = self(U, V); self.ax.plot(x, y, solid_capstyle="round", **kw)
    def poly(self, P, **kw):
        self.ax.add_patch(Polygon(self.pts(P), closed=True, joinstyle="round", **kw))

GOLD_F, GOLD_E = "#f1dca6", "#b08a3e"
LEAF = "#7fa36f"

def wheat(ax, cx, cy, s, z=5):
    T = _T(ax, cx, cy, s); lw = 0.5
    T.line([0.5, 0.5], [0.0, 0.50], color=LEAF, lw=1.1, zorder=z)
    T.line([0.5, 0.40, 0.30], [0.12, 0.24, 0.42], color=LEAF, lw=0.9, zorder=z)        # leaf
    for y in np.linspace(0.50, 0.86, 6):
        for side in (-1, 1):
            u = 0.5 + side * 0.055
            T.ell(u, y, 0.075, 0.12, side * -25, fc=GOLD_F, ec=GOLD_E, lw=lw, zorder=z + 1)
            T.line([u + side * 0.02, u + side * 0.12], [y + 0.05, y + 0.24], color=GOLD_E, lw=0.4, zorder=z)
    T.ell(0.5, 0.93, 0.07, 0.11, 0, fc=GOLD_F, ec=GOLD_E, lw=lw, zorder=z + 1)
    T.line([0.5, 0.5], [0.98, 1.12], color=GOLD_E, lw=0.4, zorder=z)

def rice(ax, cx, cy, s, z=5):
    T = _T(ax, cx, cy, s)
    T.line([0.40, 0.46, 0.50], [0.0, 0.45, 0.86], color=LEAF, lw=1.1, zorder=z)         # culm
    T.line([0.42, 0.30, 0.16], [0.18, 0.40, 0.50], color=LEAF, lw=0.9, zorder=z)
    T.line([0.44, 0.56, 0.62], [0.28, 0.44, 0.60], color=LEAF, lw=0.9, zorder=z)
    th = np.deg2rad(np.linspace(150, -40, 40)); cu, cv, r = 0.62, 0.78, 0.13
    pu, pv = cu + r * np.cos(th), cv + r * np.sin(th) - 0.25 * np.linspace(0, 1, 40) ** 2
    pu = pu - pu[0] + 0.50; pv = pv - pv[0] + 0.86
    T.line(pu, pv, color=GOLD_E, lw=0.7, zorder=z)                                      # drooping rachis
    for i in range(6, 40, 4):
        u, v = pu[i], pv[i]
        for side in (-1, 1):
            T.ell(u + side * 0.035, v - 0.035, 0.05, 0.10, side * 20, fc=GOLD_F, ec=GOLD_E, lw=0.45, zorder=z + 1)

def cow(ax, cx, cy, s, z=5):
    T = _T(ax, cx, cy, s); T.cx -= 0.16 * s * T.k; f, e = "#f4f3ee", DARK["grey"]
    for x0 in (0.18, 0.25, 0.80, 0.87):                                                 # legs
        T.poly([[x0, 0.10], [x0 + 0.06, 0.10], [x0 + 0.06, 0.42], [x0, 0.42]], fc=f, ec=e, lw=0.6, zorder=z)
        T.poly([[x0, 0.10], [x0 + 0.06, 0.10], [x0 + 0.06, 0.14], [x0, 0.14]], fc="#5c5c52", ec=e, lw=0.4, zorder=z + 1)
    body = [[0.10, 0.70], [0.16, 0.76], [0.50, 0.75], [0.78, 0.78], [0.92, 0.77], [1.02, 0.82],
            [1.08, 0.85], [1.16, 0.80], [1.22, 0.64], [1.25, 0.54], [1.21, 0.48], [1.14, 0.48],
            [1.08, 0.56], [1.00, 0.54], [0.96, 0.44], [0.94, 0.38], [0.66, 0.36], [0.50, 0.34],
            [0.30, 0.38], [0.16, 0.42], [0.10, 0.54]]
    T.poly(body, fc=f, ec=e, lw=0.7, zorder=z + 2)
    for (u, v, w, h, a) in [(0.42, 0.60, 0.17, 0.13, 15), (0.70, 0.64, 0.13, 0.10, -10), (0.22, 0.55, 0.09, 0.12, 0)]:
        T.ell(u, v, w, h, a, fc="#5c5c52", ec="none", zorder=z + 3)
    T.ell(1.04, 0.81, 0.09, 0.04, 20, fc="#5c5c52", ec="none", zorder=z + 3)        # ear
    T.ell(1.15, 0.70, 0.03, 0.03, 0, fc="#222222", ec="none", zorder=z + 3)          # eye
    T.ell(0.36, 0.33, 0.08, 0.06, 0, fc="#e9b8b0", ec=e, lw=0.4, zorder=z + 1)       # udder
    T.line([0.11, 0.06, 0.07], [0.68, 0.50, 0.28], color=e, lw=0.7, zorder=z + 1)    # tail
    T.ell(1.21, 0.505, 0.075, 0.055, 0, fc="#e9b8b0", ec=e, lw=0.4, zorder=z + 3)    # muzzle
    T.line([1.09, 1.12, 1.15], [0.84, 0.90, 0.91], color="#8a8170", lw=0.9, zorder=z + 1)  # horn

def fish(ax, cx, cy, s, z=5):
    T = _T(ax, cx, cy, s); f, e = PAL["blue"][0], DARK["blue"]
    t = np.linspace(0, np.pi, 30)
    top = np.column_stack([0.15 + 0.75 * (1 - np.cos(t)) / 2, 0.5 + 0.20 * np.sin(t)])
    bot = np.column_stack([0.15 + 0.75 * (1 + np.cos(t)) / 2, 0.5 - 0.15 * np.sin(t)])
    T.poly([[0.38, 0.66], [0.52, 0.80], [0.60, 0.69]], fc=f, ec=e, lw=0.6, zorder=z)    # dorsal fin
    T.poly([[0.17, 0.5], [0.0, 0.70], [0.04, 0.5], [0.0, 0.30]], fc=f, ec=e, lw=0.6, zorder=z)  # tail
    T.poly(np.vstack([top, bot]), fc=f, ec=e, lw=0.7, zorder=z + 1)
    T.line([0.70, 0.66, 0.70], [0.62, 0.50, 0.38], color=e, lw=0.5, zorder=z + 2)     # gill
    T.ell(0.79, 0.55, 0.045, 0.045, 0, fc="#222222", ec="none", zorder=z + 2)
    for u in (0.36, 0.46, 0.56):
        T.line([u, u + 0.04, u], [0.58, 0.50, 0.42], color=e, lw=0.35, zorder=z + 2)

def dna(ax, cx, cy, s, z=5):
    T = _T(ax, cx, cy, s)
    v = np.linspace(0.02, 0.98, 80); ph = 2 * np.pi * 1.6 * v
    u1, u2 = 0.5 + 0.22 * np.sin(ph), 0.5 - 0.22 * np.sin(ph)
    cols = [DARK["rose"], DARK["blue"], DARK["green"], DARK["sand"]]
    for i, vv in enumerate(np.linspace(0.06, 0.94, 12)):
        p = 2 * np.pi * 1.6 * vv; a, b = 0.5 + 0.22 * np.sin(p), 0.5 - 0.22 * np.sin(p)
        T.line([a, b], [vv, vv], color=cols[i % 4], lw=0.9, zorder=z)
    T.line(u1, v, color=DARK["lav"], lw=1.4, zorder=z + 1)
    T.line(u2, v, color=DARK["teal"], lw=1.4, zorder=z + 1)

def snp_chip(ax, cx, cy, s, z=5):
    """genotyping array: grid of wells coloured by genotype 0/1/2."""
    T = _T(ax, cx, cy, s)
    T.poly([[0.05, 0.05], [0.95, 0.05], [0.95, 0.95], [0.05, 0.95]], fc="#fbfbf8", ec=DARK["grey"], lw=0.7, zorder=z)
    rng = np.random.default_rng(7); cols = [PAL["blue"][1], PAL["sand"][1], PAL["rose"][1]]
    for i in range(5):
        for j in range(5):
            g = rng.choice(3, p=[0.45, 0.35, 0.20])
            T.ell(0.17 + i * 0.165, 0.17 + j * 0.165, 0.11, 0.11, 0, fc=cols[g], ec="none", zorder=z + 1)

def network(ax, cx, cy, s, z=5):
    """small feed-forward network."""
    T = _T(ax, cx, cy, s); layers = [[0.2, 0.5, 0.8], [0.12, 0.37, 0.63, 0.88], [0.5]]; us = [0.1, 0.5, 0.9]
    for a in range(2):
        for v1 in layers[a]:
            for v2 in layers[a + 1]:
                T.line([us[a], us[a + 1]], [v1, v2], color="#b5b5aa", lw=0.4, zorder=z)
    for u, L, c in zip(us, layers, ["blue", "lav", "rose"]):
        for v in L: T.ell(u, v, 0.13, 0.13, 0, fc=PAL[c][0], ec=DARK[c], lw=0.6, zorder=z + 1)

def database(ax, cx, cy, s, z=5, col="lav"):
    """stacked-disc database symbol."""
    T = _T(ax, cx, cy, s); f, e = PAL[col][0], DARK[col]
    for v0 in (0.12, 0.40, 0.68):
        t = np.linspace(0, np.pi, 30)
        body = np.vstack([np.column_stack([0.5 + 0.38 * np.cos(t[::-1]), v0 + 0.08 * np.sin(-t[::-1])]),
                          np.column_stack([0.5 + 0.38 * np.cos(t), v0 + 0.22 - 0.08 * np.sin(t) * 0 + 0.0])])
        T.poly([[0.12, v0], [0.88, v0], [0.88, v0 + 0.22], [0.12, v0 + 0.22]], fc=f, ec="none", zorder=z)
        T.ell(0.5, v0, 0.76, 0.16, 0, fc=f, ec=e, lw=0.7, zorder=z)
        T.poly([[0.12, v0], [0.88, v0], [0.88, v0 + 0.22], [0.12, v0 + 0.22]], fc=f, ec="none", zorder=z + 0.1)
        T.line([0.12, 0.12], [v0, v0 + 0.22], color=e, lw=0.7, zorder=z + 0.2)
        T.line([0.88, 0.88], [v0, v0 + 0.22], color=e, lw=0.7, zorder=z + 0.2)
        T.ell(0.5, v0 + 0.22, 0.76, 0.16, 0, fc=f, ec=e, lw=0.7, zorder=z + 0.3)
