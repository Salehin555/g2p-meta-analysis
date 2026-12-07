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
ax.text(2026.6, bottom.max() + 6, "numbers on bars: studies published", ha="right", fontsize=7.5, style="italic")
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
pcol = [("#f2f2f2", "o"), ("#cfcfcf", "s"), ("#9a9a9a", "D"), ("#4d4d4d", "o")]
fig, ax = plt.subplots(figsize=(6.6, 3.3))
for i, iss in enumerate(share.index):
    y = len(share) - 1 - i
    v = share.loc[iss].values
    ax.plot([v.min(), v.max()], [y, y], color="#bdbdbd", lw=2.2, solid_capstyle="round", zorder=1)
    ax.annotate("", xy=(v[-1], y + 0.28), xytext=(v[0], y + 0.28), arrowprops=dict(arrowstyle="-|>", color="#9e9e9e", lw=0.6, mutation_scale=6))
    for (c, mk), val, per in zip(pcol, v, share.columns):
        ax.scatter(val, y, s=38 if per != "2024–2026" else 48, marker=mk, color=c, edgecolor=BLACK, linewidth=0.7, zorder=3)
    ax.text(101, y, f"{overall[iss]:.0f}%", va="center", fontsize=8)
ax.text(101, len(share) - 0.35, "All", va="center", fontsize=8, fontweight="bold")
ax.set_yticks(range(len(share))); ax.set_yticklabels(share.index[::-1]); ax.set_xlim(-2, 100); ax.set_ylim(-0.6, len(share) - 0.2)
ax.set_xlabel("Share of studies (%)"); ax.grid(axis="y", visible=False)
handles = [Line2D([], [], marker=mk, ls="", markersize=6, markerfacecolor=c, markeredgecolor=BLACK, label=f"{p} (n = {nper[p]})") for (c, mk), p in zip(pcol, share.columns)]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=4, columnspacing=1.2, handletextpad=0.3)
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
panels = [("A   Method families (same inputs as GBLUP)", [(famlab.get(r.label, r.label), r, FAMILY.get(r.label, "teal"), r.label.startswith("All")) for _, r in fam.iterrows()]),
          ("B   Machine-learning and deep-learning algorithms", [(r.label, r, FAMILY.get(algfam.get(r.label, ""), "teal"), False) for _, r in alg.sort_values("est").iterrows()]),
          ("C   Extra information (vs the same model without it)", [(x5lab.get(r.label, r.label), r, "rose", False) for _, r in rq5.sort_values("est").iterrows()])]
nrow = sum(len(p[1]) + 1 for p in panels)
fig = plt.figure(figsize=(6.6, 0.25 * nrow + 1.0))
ax = fig.add_axes([0.30, 0.09, 0.34, 0.84])
y = nrow; yt, yl = [], []
for title, items in panels:
    ax.add_patch(Rectangle((-10, y - len(items) - 0.5), 20, len(items) + 1, facecolor="#f7f7f5", edgecolor="none", zorder=0))
    ax.text(-0.02, y, title, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8.5, fontweight="bold")
    y -= 1
    for lab, r, col, bold in items:
        ax.plot([r.pi_lb, r.pi_ub], [y, y], color="#b5b5b5", lw=0.9, zorder=1)
        ax.plot([r.ci_lb, r.ci_ub], [y, y], color=DARK[col], lw=3.0, solid_capstyle="butt", zorder=2)
        ax.scatter(r.est, y, marker="D" if bold else "o", s=22 if bold else 16, color=PAL[col][0], edgecolor=BLACK, linewidth=0.7, zorder=3)
        ax.text(1.02, y, f"{r.est:+.3f}  [{r.ci_lb:+.3f}, {r.ci_ub:+.3f}]".replace("-", "\u2212"), transform=ax.get_yaxis_transform(), va="center", fontsize=8)
        ax.text(1.80, y, f"{int(r.k):,}", transform=ax.get_yaxis_transform(), va="center", ha="right", fontsize=8)
        ax.text(1.98, y, f"{int(r.m_studies)}", transform=ax.get_yaxis_transform(), va="center", ha="right", fontsize=8)
        yt.append(y); yl.append(lab); y -= 1
ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=8); ax.tick_params(axis="y", length=0)
ax.axvline(0, color=BLACK, lw=0.7, ls=(0, (3, 2))); ax.set_xlim(-0.65, 1.12); ax.set_ylim(0.3, nrow + 0.7)
ax.grid(axis="y", visible=False); ax.spines["left"].set_visible(False)
ax.set_xlabel(r"$\Delta z$ = atanh($r_{method}$) − atanh($r_{reference}$)")
top = ax.secondary_xaxis("top", functions=(dr_of, dz_of)); top.set_xticks([-0.2, 0, 0.2, 0.4])
top.set_xlabel(f"Equivalent difference in r at r$_0$ = {R0:.2f}", fontsize=8.5)
for xx, h in [(1.02, r"$\Delta z$  [95% CI]"), (1.80, "k"), (1.98, "m")]:
    ax.text(xx, nrow + 0.95, h, transform=ax.get_yaxis_transform(), ha="left" if xx < 1.1 else "right", va="bottom", fontsize=8, fontweight="bold")
leg = [Line2D([], [], color="#555555", lw=3.0, label="95% confidence interval (color = family)"), Line2D([], [], color="#b5b5b5", lw=0.9, label="95% prediction interval")]
fig.legend(handles=leg, loc="lower center", bbox_to_anchor=(0.5, -0.005), ncol=2, fontsize=8)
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
