"""
03_figures.py — data figures in the house style (figstyle.py): pale fills, mid-tone edges, black Times New Roman text.
Fig 4 stacked bars (trends) · Fig 5 heat map (coverage) · Fig 6 dot-range (audit by period) · Fig 7 forest with Δr axis ·
Fig 8 meta-regression with confidence bands · Fig S1 contour-enhanced funnels · Fig S2 sensitivity forest · Tables 4–5 data.
"""
import os, sys, warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metalib import fit_3level
from figstyle import PAL, DARK, FAMILY, BLACK, GRID, setup, save
warnings.filterwarnings("ignore"); setup()

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "analysis", "data"); RES = os.path.join(BASE, "analysis", "results")
FIG = os.path.join(BASE, "analysis", "figures"); os.makedirs(FIG, exist_ok=True)
E = pd.read_csv(os.path.join(DATA, "effects_all.csv"))
M = pd.read_csv(os.path.join(DATA, "effects_meta.csv"))
S = pd.read_csv(os.path.join(DATA, "studies.csv"))
R0 = float(M[~M.extra_info_contrast].r_b.median())
dr_of = lambda dz: np.tanh(np.arctanh(R0) + dz) - R0
dz_of = lambda dr: np.arctanh(np.clip(R0 + dr, -0.999, 0.999)) - np.arctanh(R0)
P = lambda f: os.path.join(FIG, f)

# ============================================================ Fig 4 — stacked bars by year
order = ["Kernel/non-additive LMM", "Bayesian", "Classical ML", "Deep learning", "Integrative"]
labels = {"Kernel/non-additive LMM": "Kernel / non-additive LMM", "Bayesian": "Bayesian shrinkage", "Classical ML": "Classical ML",
          "Deep learning": "Deep learning", "Integrative": "Integrative (extra data)"}
hatch = {"Deep learning": "////", "Integrative": "...."}
fam_of_study = E.groupby("pid").family2.apply(lambda s: set(s.dropna()))
yr = S.set_index("pid").pub_year
years = np.arange(2010, 2027)
cnt = pd.DataFrame(0, index=years, columns=order)
for pid, fams in fam_of_study.items():
    y = yr.get(pid)
    if pd.isna(y) or int(y) not in cnt.index: continue
    for f in fams:
        if f in order: cnt.loc[int(y), f] += 1
fig, ax = plt.subplots(figsize=(6.6, 3.3))
bottom = np.zeros(len(years))
for f in order:
    fc, ec = PAL[FAMILY[f]]
    ax.bar(years, cnt[f], 0.72, bottom=bottom, color=fc, edgecolor=ec, linewidth=0.8, hatch=hatch.get(f), label=labels[f])
    bottom += cnt[f].values
n_studies = pd.Series({y: sum(1 for p, v in yr.items() if v == y) for y in years})
for x, (b, n) in enumerate(zip(bottom, n_studies)):
    if n: ax.text(years[x], b + 1, str(n), ha="center", va="bottom", fontsize=7.5)
ax.set_xticks(years); ax.set_xticklabels([str(y) if y % 2 == 0 else "" for y in years])
ax.set_ylabel("Method families evaluated (study count)"); ax.set_xlim(2009.4, 2026.6); ax.grid(axis="x", visible=False)
ax.legend(loc="upper left", ncol=1, handlelength=1.6, handleheight=1.0)
ax.text(2026.6, bottom.max() + 6, "numbers on bars: studies published", ha="right", fontsize=7.5)
save(fig, P("Fig4_trends_by_family")); cnt.to_csv(os.path.join(RES, "Fig4_data_counts.csv"))

# ============================================================ Fig 5 — coverage heat map
CANON = ["yield", "quality", "disease", "abiotic_stress", "phenology", "morphology", "production", "reproduction",
         "health", "carcass_meat", "feed_efficiency", "behaviour", "other"]
pretty = {"abiotic_stress": "abiotic stress", "carcass_meat": "carcass / meat", "feed_efficiency": "feed efficiency", "behaviour": "behavior"}
g = E.dropna(subset=["group"]).copy(); g = g[~g.group.str.lower().isin(["simulated", "other", ""])]
g["group"] = g.group.str.lower().str.split(";").str[0].str.strip()
g["trait_category"] = g.trait_category.fillna("other").str.lower().str.split(r"[;,/]")
g = g.explode("trait_category"); g["trait_category"] = g.trait_category.str.strip().where(lambda s: s.isin(CANON), "other")
ct = g.groupby(["group", "trait_category"]).pid.nunique().unstack(fill_value=0)
ct = ct.loc[ct.sum(1).sort_values(ascending=False).index, [c for c in CANON if c in ct.columns]]
cmap = LinearSegmentedColormap.from_list("pale_blue", ["#ffffff", PAL["blue"][0], PAL["blue"][1], DARK["blue"]])
fig, ax = plt.subplots(figsize=(7.0, 2.9))
ax.imshow(ct.values, cmap=cmap, aspect="auto", vmin=0, vmax=ct.values.max())
ax.set_xticks(range(ct.shape[1])); ax.set_xticklabels([pretty.get(c, c) for c in ct.columns], rotation=35, ha="right")
ax.set_yticks(range(ct.shape[0])); ax.set_yticklabels([s.capitalize() for s in ct.index])
ax.set_xticks(np.arange(-.5, ct.shape[1]), minor=True); ax.set_yticks(np.arange(-.5, ct.shape[0]), minor=True)
ax.grid(which="minor", color="white", linewidth=1.6); ax.grid(which="major", visible=False); ax.tick_params(which="minor", length=0); ax.tick_params(which="major", length=0)
for s in ax.spines.values(): s.set_visible(False)
for i in range(ct.shape[0]):
    for j in range(ct.shape[1]):
        v = ct.values[i, j]
        ax.text(j, i, v if v else "", ha="center", va="center", fontsize=8, color=BLACK)
ax.set_xlabel("Trait category"); ax.set_ylabel("Species group")
save(fig, P("Fig5_coverage_heatmap")); ct.to_csv(os.path.join(RES, "Fig5_data_coverage.csv"))

# ============================================================ Fig 6 — dot-range plot of audit issues by period
A = S.copy()
A["period"] = pd.cut(A.pub_year, [2009, 2015, 2020, 2023, 2026], labels=["2010–2015", "2016–2020", "2021–2023", "2024–2026"])
low = lambda c: A[c].fillna("").astype(str).str.lower()
issues = {
    "Random cross-validation only": low("validation_design").eq("random_cv"),
    "Incomplete reporting (n, markers, h², SE)": (low("reports_n").eq("no") | low("reports_markers").eq("no") | low("reports_h2").eq("no") | low("reports_sd_se").eq("no")),
    "No code shared": ~low("open_code").isin(["yes", "partial"]),
    "No data shared": ~low("open_data").isin(["yes", "partial"]),
    "Tuning favors the new method": low("tuning_symmetry").eq("asymmetric_favours_new"),
    "High leakage risk": low("leakage_risk").eq("high"),
    "No GBLUP or rrBLUP baseline": ~low("baseline_included").isin(["gblup", "rrblup"]),
}
elig = A[low("eligible_meta").ne("no") & A.period.notna()]
share = pd.DataFrame({k: v[elig.index].groupby(elig.period).mean() * 100 for k, v in issues.items()}).T
overall = pd.Series({k: v[elig.index].mean() * 100 for k, v in issues.items()})
nper = elig.period.value_counts().reindex(share.columns)
order = [("Fairness of comparison", "blue", ["Random cross-validation only", "Tuning favors the new method", "High leakage risk", "No GBLUP or rrBLUP baseline"]),
         ("Reporting and openness", "sand", ["Incomplete reporting (n, markers, h², SE)", "No code shared", "No data shared"])]
pcol = [("#e6eef6", "o"), ("#b3c7dd", "s"), ("#7c9cbf", "D"), ("#3f5f86", "o")]
WORSE, BETTER = DARK["rose"], DARK["green"]
nrow = sum(len(g[2]) + 1 for g in order)
fig = plt.figure(figsize=(6.8, 3.9))
ax = fig.add_axes([0.335, 0.20, 0.50, 0.76]); bx = fig.add_axes([0.87, 0.20, 0.11, 0.76], sharey=ax)
y = nrow - 1; yt, yl = [], []
for gname, gcol, items in order:
    for a_ in (ax, bx):
        a_.add_patch(Rectangle((-5, y - len(items) - 0.45), 120, len(items) + 0.9, facecolor=PAL[gcol][0], edgecolor="none", alpha=0.55, zorder=0))
    ax.text(-0.02, y + 0.05, gname, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8.5, fontweight="bold")
    y -= 1
    for iss in items:
        v = share.loc[iss].values
        ax.plot([v.min(), v.max()], [y, y], color="#c9c9c2", lw=3.2, solid_capstyle="round", zorder=1)
        col = WORSE if v[-1] > v[0] else BETTER
        ax.annotate("", xy=(v[-1], y + 0.33), xytext=(v[0], y + 0.33), arrowprops=dict(arrowstyle="-|>", color=col, lw=0.9, mutation_scale=7))
        for (c, mk), val, per in zip(pcol, v, share.columns):
            ax.scatter(val, y, s=40 if per != "2024–2026" else 50, marker=mk, color=c, edgecolor="#2b2b2b", linewidth=0.6, zorder=3)
        bx.barh(y, overall[iss], height=0.56, color=PAL[gcol][0], edgecolor=PAL[gcol][1], linewidth=0.8, zorder=2)
        bx.text(overall[iss] + 3, y, f"{overall[iss]:.0f}%", va="center", fontsize=8)
        yt.append(y); yl.append(iss); y -= 1
ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=8.2); ax.tick_params(axis="y", length=0)
ax.set_xlim(-3, 100); ax.set_ylim(-0.6, nrow - 0.4); ax.set_xlabel("Share of studies by period (%)")
ax.grid(axis="y", visible=False); ax.spines["left"].set_visible(False)
bx.set_xlim(0, 100); bx.set_xticks([0, 50, 100]); bx.set_xticklabels(["0", "50", "100"], fontsize=7.5); bx.tick_params(axis="y", left=False, labelleft=False)
bx.grid(axis="y", visible=False); bx.spines["left"].set_visible(False); bx.set_xlabel("Share (%)")
bx.set_title("All 181 studies", fontsize=8.5, fontweight="bold", pad=3)
handles = [Line2D([], [], marker=mk, ls="", markersize=6, markerfacecolor=c, markeredgecolor="#2b2b2b", label=f"{p} (n = {nper[p]})") for (c, mk), p in zip(pcol, share.columns)]
handles += [Line2D([], [], color=WORSE, lw=1.2, marker=">", markersize=4, label="Increased over time"), Line2D([], [], color=BETTER, lw=1.2, marker="<", markersize=4, label="Decreased over time")]
fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.52, -0.005), ncol=3, columnspacing=1.4, handletextpad=0.4, fontsize=8)
save(fig, P("Fig6_audit_by_period")); share.to_csv(os.path.join(RES, "Fig6_data_audit_share.csv"))
t5 = pd.DataFrame({"issue": list(issues), "studies_with_issue": [int(v[elig.index].sum()) for v in issues.values()],
                   "share": [float(v[elig.index].mean()) for v in issues.values()], "n_studies": len(elig)})
t5.to_csv(os.path.join(RES, "Table5_audit_summary.csv"), index=False)

# ============================================================ Fig 7 — forest plot with Δr axis
fam = pd.read_csv(os.path.join(RES, "RQ2_pooled_by_family.csv"))
alg = pd.read_csv(os.path.join(RES, "RQ2_pooled_by_algorithm.csv")); alg = alg[~alg.label.isin(["other", "Other ML"])]
rq5 = pd.read_csv(os.path.join(RES, "RQ5_extra_information.csv"))
algfam = M.groupby("algo").family2.agg(lambda s: s.mode().iat[0])
famlab = {"Additive LMM variant": "Additive LMM variants", "Kernel/non-additive LMM": "Kernel / non-additive LMM", "Bayesian": "Bayesian shrinkage",
          "Classical ML": "Classical ML", "Deep learning": "Deep learning", "All ML + DL (non-linear learners)": "All ML and DL"}
x5lab = {"Omics (transcriptome/metabolome/microbiome)": "Omics layers", "Phenomic (spectral/UAV)": "Phenomic data", "Pedigree / single-step": "Pedigree / single-step",
         "G×E / multi-environment": "G×E / multi-environment", "Multi-trait": "Multi-trait", "Environmental covariates": "Environmental covariates"}
panels = [("A   Method families (same inputs as GBLUP)", "blue", [(famlab.get(r.label, r.label), r, FAMILY.get(r.label, "teal"), r.label.startswith("All")) for _, r in fam.iterrows()]),
          ("B   Machine-learning and deep-learning algorithms", "green", [(r.label + (r"$^{\dagger}$" if r.label.startswith("RNN") else ""), r, FAMILY.get(algfam.get(r.label, ""), "teal"), False) for _, r in alg.sort_values("est").iterrows()]),
          ("C   Extra information (vs the same model without it)", "rose", [(x5lab.get(r.label, r.label), r, "rose", False) for _, r in rq5.sort_values("est").iterrows()])]
nrow = sum(len(p[2]) + 1 for p in panels)
fig = plt.figure(figsize=(6.8, 0.25 * nrow + 1.55))
ax = fig.add_axes([0.30, 0.15, 0.34, 0.78])
XL = (-0.65, 1.12)
ax.axvspan(-0.025, 0.025, color=PAL["teal"][0], zorder=0.4, lw=0)
ax.axvline(-0.025, color=PAL["teal"][1], lw=0.5, zorder=0.5); ax.axvline(0.025, color=PAL["teal"][1], lw=0.5, zorder=0.5)
y = nrow; yt, yl = [], []; zebra = 0
for title, pc, items in panels:
    ax.add_patch(Rectangle((XL[0], y - 0.5), XL[1] - XL[0], 1, facecolor=PAL[pc][0], edgecolor="none", zorder=0.3))
    ax.text(-0.02, y, title, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8.5, fontweight="bold")
    y -= 1
    for lab, r, col, summ in items:
        if zebra % 2 == 0:
            ax.add_patch(Rectangle((XL[0], y - 0.5), XL[1] - XL[0], 1, facecolor="#f5f5f2", edgecolor="none", zorder=0.2))
        zebra += 1
        ax.plot([r.pi_lb, r.pi_ub], [y, y], color="#a9a9a2", lw=0.8, zorder=1)
        for xe in (r.pi_lb, r.pi_ub): ax.plot([xe, xe], [y - 0.13, y + 0.13], color="#a9a9a2", lw=0.8, zorder=1)
        if summ:
            ax.add_patch(plt.Polygon([[r.ci_lb, y], [r.est, y + 0.32], [r.ci_ub, y], [r.est, y - 0.32]], closed=True,
                                     facecolor=PAL[col][0], edgecolor=DARK[col], lw=1.0, zorder=3))
        else:
            ax.plot([r.ci_lb, r.ci_ub], [y, y], color=DARK[col], lw=3.4, solid_capstyle="round", zorder=2)
            ax.scatter(r.est, y, marker="o", s=20, color="white", edgecolor=DARK[col], linewidth=1.1, zorder=3)
        fw = "bold" if summ else "normal"
        ax.text(1.02, y, f"{r.est:+.3f}  [{r.ci_lb:+.3f}, {r.ci_ub:+.3f}]".replace("-", "\u2212"), transform=ax.get_yaxis_transform(), va="center", fontsize=8, fontweight=fw)
        ax.text(1.80, y, f"{int(r.k):,}", transform=ax.get_yaxis_transform(), va="center", ha="right", fontsize=8, fontweight=fw)
        ax.text(1.98, y, f"{int(r.m_studies)}", transform=ax.get_yaxis_transform(), va="center", ha="right", fontsize=8, fontweight=fw)
        yt.append(y); yl.append(lab); y -= 1
ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=8); ax.tick_params(axis="y", length=0)
for t_, (lab, r, col, summ) in zip(ax.get_yticklabels(), [it for p in panels for it in p[2]]):
    if summ: t_.set_fontweight("bold")
ax.axvline(0, color=BLACK, lw=0.7, ls=(0, (3, 2)), zorder=1.5); ax.set_xlim(*XL); ax.set_ylim(0.5, nrow + 0.5)
ax.grid(axis="y", visible=False); ax.grid(axis="x", color="#e6e6e0", lw=0.5, zorder=0.25); ax.spines["left"].set_visible(False)
ax.set_xlabel(r"$\Delta z$ = atanh($r_{method}$) − atanh($r_{reference}$)")
top = ax.secondary_xaxis("top", functions=(dr_of, dz_of)); top.set_xticks([-0.2, 0, 0.2, 0.4])
top.set_xlabel(f"Equivalent difference in r at r$_0$ = {R0:.2f}", fontsize=8.5)
for xx, h in [(1.02, r"$\Delta z$  [95% CI]"), (1.80, "k"), (1.98, "m")]:
    ax.text(xx, nrow + 0.75, h, transform=ax.get_yaxis_transform(), ha="left" if xx < 1.1 else "right", va="bottom", fontsize=8, fontweight="bold")
fl = [("Additive LMM", "grey"), ("Kernel", "blue"), ("Bayesian", "sand"), ("Classical ML", "green"), ("Deep learning", "lav"), ("ML and DL", "teal"), ("Extra information", "rose")]
leg1 = [Line2D([], [], color=DARK[c], lw=3.4, solid_capstyle="round", label=l) for l, c in fl]
leg2 = [Line2D([], [], color="#a9a9a2", lw=0.8, marker="|", markersize=5, label="95% prediction interval"),
        Patch(facecolor=PAL["teal"][0], edgecolor=PAL["teal"][1], lw=0.5, label=r"Equivalence margin ($\pm$0.025)"),
        Patch(facecolor=PAL["teal"][0], edgecolor=DARK["teal"], lw=1.0, label="Pooled ML and DL (diamond = 95% CI)")]
fig.legend(handles=leg1, loc="lower center", bbox_to_anchor=(0.5, 0.05), ncol=7, fontsize=7.6, columnspacing=1.0, handlelength=1.6, handletextpad=0.4)
fig.legend(handles=leg2, loc="lower center", bbox_to_anchor=(0.5, 0.024), ncol=3, fontsize=7.6, columnspacing=1.4, handlelength=1.6, handletextpad=0.4)
fig.text(0.5, 0.008, r"$^{\dagger}$RNN/LSTM: three studies, dominated by one study with high leakage risk", ha="center", fontsize=7.4)
save(fig, P("Fig7_forest_pooled_differences"))

# ============================================================ Fig 8 — meta-regression with confidence bands
nl = M[~M.extra_info_contrast & M.family2.isin(["Classical ML", "Deep learning"])].copy()
fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=True)
for ax, var, lab, tag in [(axes[0], "log_ntrain", "Training-set size", "A"), (axes[1], "h2", "Reported heritability", "B")]:
    d = nl.dropna(subset=[var])
    agg = d.groupby(["dataset_key", "family2"]).agg(x=(var, "mean"), y=("yi", "mean"), w=("vi", lambda v: (1 / v).sum())).reset_index()
    for f, mk in [("Classical ML", "o"), ("Deep learning", "s")]:
        a = agg[agg.family2 == f]
        ax.scatter(a.x, a.y, s=6 + 70 * np.sqrt(a.w / agg.w.max()), marker=mk, color=PAL[FAMILY[f]][0], edgecolor=DARK[FAMILY[f]], linewidth=0.6, alpha=0.9, label=f, zorder=2)
    X = np.column_stack([np.ones(len(d)), d[var].values])
    fit = fit_3level(d.yi, d.vi, X, d.pid, d.dataset_key, terms=["b0", "b1"])
    xs = np.linspace(d[var].quantile(0.01), d[var].quantile(0.99), 80); Xs = np.column_stack([np.ones_like(xs), xs])
    pr = Xs @ fit.beta; se = np.sqrt(np.einsum("ij,jk,ik->i", Xs, fit.vcov_rob, Xs))
    ax.fill_between(xs, pr - 1.96 * se, pr + 1.96 * se, color="#d9d9d9", alpha=0.7, lw=0, zorder=1)
    ax.plot(xs, pr, color=BLACK, lw=1.3, zorder=3)
    t = fit.table().iloc[1]
    unit = " per tenfold n" if var == "log_ntrain" else " per unit"
    ax.text(0.03, 0.97, tag, transform=ax.transAxes, va="top", fontsize=10, fontweight="bold", zorder=5)
    ax.text(0.97, 0.03, f"slope{unit} = {t.estimate:+.3f}, p = {t.p_robust:.2f}\nk = {fit.k:,}; studies = {fit.m_studies}".replace("-", "\u2212"), transform=ax.transAxes, va="bottom", ha="right", fontsize=8, bbox=dict(boxstyle="round,pad=0.25", fc=(1, 1, 1, 0.85), ec="#bdbdbd", lw=0.6), zorder=5)
    ax.axhline(0, color=BLACK, lw=0.6, ls=(0, (3, 2))); ax.set_xlabel(lab)
    if var == "log_ntrain": ax.set_xticks([2, 3, 4, 5]); ax.set_xticklabels(["100", "1,000", "10,000", "100,000"])
axes[0].set_ylabel(r"$\Delta z$ vs GBLUP (dataset-trait mean)"); axes[0].set_ylim(-0.6, 0.6)
axes[1].legend(loc="upper right", markerscale=1.0, frameon=True, framealpha=0.9, edgecolor="#bdbdbd")
save(fig, P("Fig8_metaregression_bubbles"))

# ============================================================ Fig S1 — contour-enhanced funnel plots
fams = ["Kernel/non-additive LMM", "Bayesian", "Classical ML", "Deep learning"]
fig, axes = plt.subplots(1, 4, figsize=(7.4, 2.5), sharey=True)
for ax, f in zip(axes, fams):
    d = M[~M.extra_info_contrast & (M.family2 == f)]; se = np.sqrt(d.vi); smax = max(0.24, se.quantile(0.999))
    s = np.linspace(0, smax, 60)
    ax.fill_betweenx(s, -2.58 * s, 2.58 * s, color="#c8c8c8", lw=0); ax.fill_betweenx(s, -1.96 * s, 1.96 * s, color="#e6e6e6", lw=0)
    ax.scatter(d.yi, se, s=4, color=PAL[FAMILY[f]][1], alpha=0.35, edgecolor="none")
    mu = fam.set_index("label").est.get(f, 0); ax.axvline(mu, color=BLACK, lw=0.8); ax.axvline(0, color=BLACK, lw=0.5, ls=(0, (3, 2)))
    ax.set_title(famlab.get(f, f), fontsize=8.5); ax.set_xlim(-1.2, 1.2); ax.set_ylim(smax, 0)
    print("S1 outside", f, int(((d.yi.abs() > 1.2) | (se > smax)).sum()), len(d)); ax.set_xlabel(r"$\Delta z$")
axes[0].set_ylabel("Standard error")
fig.legend(handles=[Patch(color="#e6e6e6", label="p > 0.05"), Patch(color="#c8c8c8", label="0.01 < p < 0.05"), Patch(color="white", ec="#cccccc", label="p < 0.01")],
           loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.12), fontsize=7.5)
save(fig, P("FigS1_funnel_plots"))

# ============================================================ Fig S2 — sensitivity forest (ML + DL, DL, kernels)
sens = pd.read_csv(os.path.join(RES, "sensitivity_analyses.csv"))
keep = ["Main analysis (rho = 0.8)", "rho = 0.5", "rho = 0.9", "Exclude high leakage-risk studies", "Symmetric tuning only", "Low leakage AND symmetric tuning",
        "Exclude values read/digitised from figures", "Exclude accuracies above sqrt(h2)", "Random CV only", "Structured/forward validation only",
        "GBLUP/rrBLUP baseline only", "Trim outliers (|robust z| > 3)", "Include broken-baseline rows", "One estimate per study-dataset (best method only)"]
pretty_s = {"Main analysis (rho = 0.8)": "Main analysis (ρ = 0.8)", "rho = 0.5": "ρ = 0.5", "rho = 0.9": "ρ = 0.9", "Exclude high leakage-risk studies": "Exclude high leakage risk",
            "Low leakage AND symmetric tuning": "Low leakage and symmetric tuning", "Exclude values read/digitised from figures": "Exclude values read from figures",
            "Exclude accuracies above sqrt(h2)": "Exclude accuracies above √h²", "Structured/forward validation only": "Structured or forward validation",
            "GBLUP/rrBLUP baseline only": "GBLUP or rrBLUP baseline only", "Trim outliers (|robust z| > 3)": "Trim outliers (|z| > 3)",
            "Include broken-baseline rows": "Restore failed-baseline rows", "One estimate per study-dataset (best method only)": "Best method per dataset only"}
groups = [("All ML + DL", "All ML and DL", "grey"), ("Deep learning", "Deep learning", "lav"), ("Kernel/non-additive LMM", "Kernel / non-additive LMM", "blue")]
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.6), sharey=True)
for ax, (fk, ft, col) in zip(axes, groups):
    d = sens[(sens.family == fk) & sens.label.isin(keep)].set_index("label").reindex(keep).dropna(subset=["est"])
    main = d.loc["Main analysis (rho = 0.8)"]
    ax.axvspan(main.ci_lb, main.ci_ub, color=PAL[col][0], zorder=0)
    for i, (lab, r) in enumerate(d.iterrows()):
        yy = len(keep) - 1 - keep.index(lab)
        ax.plot([r.ci_lb, r.ci_ub], [yy, yy], color=DARK[col], lw=1.8, solid_capstyle="butt")
        ax.scatter(r.est, yy, s=22, marker="D" if lab.startswith("One") else "o", color="white", edgecolor=BLACK, linewidth=0.7, zorder=3)
    ax.axvline(0, color=BLACK, lw=0.6, ls=(0, (3, 2))); ax.set_title(ft, fontsize=8.5); ax.set_xlabel(r"$\Delta z$ (95% CI)"); ax.grid(axis="y", visible=False)
axes[0].set_yticks(range(len(keep))); axes[0].set_yticklabels([pretty_s.get(k, k) for k in keep][::-1], fontsize=7.8)
save(fig, P("FigS2_sensitivity_MLDL"))

# ============================================================ Table 4 data
inc = S[S.pid.isin(M.pid)]
def vc(s): return "; ".join(f"{k} {v}" for k, v in s.value_counts().items())
t4 = pd.DataFrame([("Studies contributing effect sizes", len(inc)), ("Effect sizes (all contrasts)", len(M)), ("Dataset-traits", M.dataset_key.nunique()),
                   ("Median training size (IQR)", f"{M.n_train.median():.0f} ({M.n_train.quantile(.25):.0f}–{M.n_train.quantile(.75):.0f})"),
                   ("Median markers (IQR)", f"{M.n_markers.median():.0f} ({M.n_markers.quantile(.25):.0f}–{M.n_markers.quantile(.75):.0f})"),
                   ("Median baseline accuracy r (IQR)", f"{M.r_b.median():.2f} ({M.r_b.quantile(.25):.2f}–{M.r_b.quantile(.75):.2f})")], columns=["characteristic", "value"])
t4.to_csv(os.path.join(RES, "Table4_characteristics.csv"), index=False)
print("figures written")
