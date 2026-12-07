"""Build Manuscript/supplementary.tex.
Table S1 PRISMA 2020 checklist · Table S2 Python (CR1) vs R metafor/clubSandwich (CR2) · Fig S1 funnels · Fig S2 sensitivity ·
Table S3 all 192 included studies with the six audit ratings · Table S4 all univariable moderator results."""
import csv, os, sys
import pandas as pd
WS, MS = sys.argv[1], sys.argv[2]
S = pd.read_csv(os.path.join(WS, "analysis", "data", "studies.csv"))
M = pd.read_csv(os.path.join(WS, "analysis", "data", "effects_meta.csv"))
key = {r["pid"]: r["bibkey"] for r in csv.DictReader(open(os.path.join(MS, "refs_keymap.csv"), encoding="utf-8"))}
k = M.groupby("pid").size()
short = {"Kernel/non-additive LMM": "Kernel", "Additive LMM variant": "LMM", "Classical ML": "ML", "Deep learning": "DL", "Bayesian": "Bayes"}
fam = M[~M.extra_info_contrast].groupby("pid").family2.apply(lambda s: ", ".join(sorted({short.get(x, x) for x in s})))
def esc(s):
    s = "" if pd.isna(s) else str(s)
    for a, b in [("&", "\\&"), ("%", "\\%"), ("_", " "), ("#", "\\#"), ("\u2212", "$-$"), ("\u00d7", "$\\times$"), ("\u00b2", "$^2$")]: s = s.replace(a, b)
    return s
low = lambda v: "" if pd.isna(v) else str(v).lower()
def tun(v):
    v = low(v); return "Asym" if v.startswith("asym") else ("Sym" if v.startswith("sym") else ("--" if not v else "Unclear"))
def val(v):
    v = low(v)
    return {"random_cv": "Random", "structured": "Struct", "forward": "Forward", "independent": "Indep"}.get(v, v.replace("_", " ").capitalize()[:8] or "--")
def yn(v):
    v = low(v); return "Yes" if v in ("yes", "partial") else ("No" if v else "--")
def rep_ok(r):
    vals = [low(getattr(r, c)) for c in ("reports_n", "reports_markers", "reports_h2", "reports_sd_se")]
    return "Full" if all(v == "yes" for v in vals) else "Incompl."
rows = []
for r in S.sort_values("pid").itertuples():
    audited = low(r.eligible_meta) != "no"
    grp = esc(str(r.group).split(";")[0]).capitalize()
    a = [tun(r.tuning_symmetry), esc(low(r.leakage_risk).capitalize() or "--"), val(r.validation_design),
         "Yes" if low(r.baseline_included) in ("gblup", "rrblup") else "No", rep_ok(r), yn(r.open_code), yn(r.open_data)] if audited else ["\\multicolumn{7}{c}{not audited}"]
    rows.append(f"{r.pid} & \\citet{{{key.get(r.pid, '')}}} & {grp} & {'Yes' if r.pid in k.index else 'No'} & {int(k.get(r.pid, 0))} & {esc(fam.get(r.pid, ''))} & " + " & ".join(a) + " \\\\")

# Table S2: CR1 vs CR2
py = pd.read_csv(os.path.join(WS, "analysis", "results", "RQ2_pooled_by_family.csv"))
rr = pd.read_csv(os.path.join(WS, "analysis", "results_R", "RQ2_pooled_by_family_metafor.csv"))
py["family"] = py.label.replace({"All ML + DL (non-linear learners)": "All ML + DL"})
J = py.merge(rr, on="family", suffixes=("_py", "_r"))
f3 = lambda x: f"{x:+.3f}".replace("-", "$-$")
s2 = []
for r in J.itertuples():
    s2.append(f"{esc(r.family.replace('Kernel/non-additive LMM', 'Kernel / non-additive LMM'))} & {f3(r.est_py)} & ({f3(r.ci_lb_py)}, {f3(r.ci_ub_py)}) & ({f3(r.pi_lb_py)}, {f3(r.pi_ub_py)}) & "
              f"{f3(r.est_r)} & ({f3(r.ci_lb_r)}, {f3(r.ci_ub_r)}) & ({f3(r.pi_lb_r)}, {f3(r.pi_ub_r)}) \\\\")
maxdiff = max((J[a + "_py"] - J[a + "_r"]).abs().max() for a in ["est", "ci_lb", "ci_ub", "pi_lb", "pi_ub"])
print("max CR1/CR2 limit difference", round(maxdiff, 4))

# Table S4: univariable moderators
U = pd.read_csv(os.path.join(WS, "analysis", "results", "RQ3_moderators_univariable.csv"))
s4 = []
for r in U.itertuples():
    p = f"{r.p_robust:.3f}" if r.p_robust >= 0.001 else "$<$0.001"
    s4.append(f"{esc(r.subset)} & {esc(r.moderator)} & {int(r.k)} & {int(r.studies)} & {f3(r.coef)} & ({f3(r.ci_lb)}, {f3(r.ci_ub)}) & {p} \\\\")

PRISMA = [
("Title", "1", "Identify the report as a systematic review", "Title"),
("Abstract", "2", "Structured abstract (PRISMA 2020 for Abstracts)", "Abstract"),
("Introduction", "3", "Rationale", "Section 1"),
("", "4", "Objectives", "Section 1 (RQ1--RQ6)"),
("Methods", "5", "Eligibility criteria", "Section 3.1; Table 4"),
("", "6", "Information sources and dates", "Section 3.1; Table 4"),
("", "7", "Search strategy", "Table 4"),
("", "8", "Selection process", "Section 3.1"),
("", "9", "Data collection process", "Section 3.2"),
("", "10a--b", "Data items", "Section 3.2"),
("", "11", "Study risk of bias assessment", "Section 3.2; Table 5"),
("", "12", "Effect measures", "Section 3.3"),
("", "13a--f", "Synthesis methods", "Section 3.3"),
("", "14", "Reporting bias assessment", "Section 3.4"),
("", "15", "Certainty assessment", "Section 3.4"),
("Results", "16a", "Study selection", "Section 4.1; Fig. 3"),
("", "16b", "Excluded studies", "Section 4.1; Fig. 3"),
("", "17", "Study characteristics", "Section 4.2; Table 6; Table S3"),
("", "18", "Risk of bias in studies", "Section 4.3; Table 7; Table S3"),
("", "19", "Results of individual studies", "Repository (effect-level data)"),
("", "20a--d", "Results of syntheses", "Sections 4.4--4.6; Tables 9--10; Figs. 7--8; Table S4"),
("", "21", "Reporting biases", "Section 4.7; Fig. S1"),
("", "22", "Certainty of evidence", "Section 4.7; Table 12"),
("Discussion", "23a--d", "Interpretation, limitations, implications", "Section 6"),
("Other information", "24a--c", "Registration and protocol", "Section 3.1; \\textcolor{red}{[registration status]}"),
("", "25", "Support", "Declarations (no funding)"),
("", "26", "Competing interests", "Declarations"),
("", "27", "Availability of data, code and other materials", "Declarations (data and code availability)"),
]
s1 = [f"{a} & {b} & {c} & {d} \\\\" for a, b, c, d in PRISMA]

tex = r"""\documentclass[3p,times,authoryear]{elsarticle}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{graphicx}\usepackage{booktabs}\usepackage{longtable}\usepackage{xcolor}
\usepackage[colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue]{hyperref}\newcommand{\doi}[1]{\href{https://doi.org/#1}{\nolinkurl{#1}}}\graphicspath{{figures/}}\biboptions{authoryear,round}
\renewcommand{\thefigure}{S\arabic{figure}}\renewcommand{\thetable}{S\arabic{table}}
\begin{document}
\section*{Supplementary material}
\textit{Statistical and machine learning methods for genotype-to-phenotype prediction: a systematic review and meta-analysis}

The extraction codebook, the effect-level and study-level extraction sheets and the analysis code (Python and R) are available in the project repository (\url{https://github.com/Salehin555/g2p-meta-analysis}).

{\small
\begin{longtable}{@{}p{2.2cm}p{1.1cm}p{6.0cm}p{5.6cm}@{}}
\caption{PRISMA 2020 checklist: where each item is reported.}\\
\toprule Section & Item & Topic & Location \\ \midrule\endfirsthead
\toprule Section & Item & Topic & Location \\ \midrule\endhead
""" + "\n".join(s1) + r"""
\bottomrule
\end{longtable}}

\begin{table}[!htbp]\centering\footnotesize
\caption{Pooled $\Delta z$ by method family from the Python implementation (CR1, $m-p$ degrees of freedom) and from R metafor 5.2.1 with clubSandwich 0.7.13 (CR2, Satterthwaite degrees of freedom). CI: 95\% confidence interval; PI: 95\% prediction interval.}
\begin{tabular}{@{}lcccccc@{}}
\toprule
 & \multicolumn{3}{c}{Python, CR1} & \multicolumn{3}{c}{R, CR2} \\ \cmidrule(lr){2-4}\cmidrule(l){5-7}
Family & $\Delta z$ & CI & PI & $\Delta z$ & CI & PI \\ \midrule
""" + "\n".join(s2) + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]\centering\includegraphics[width=\textwidth]{FigS1_funnel_plots.pdf}
\caption{Contour-enhanced funnel plots of the accuracy difference from GBLUP ($\Delta z$) against its standard error, by method family. Shading marks the regions where an estimate would be significant at $p < 0.05$ and $p < 0.01$; the solid line is the pooled estimate and the dashed line zero. Axes are truncated at $|\Delta z| = 1.2$; 8 of 8,936 estimates fall outside.}\end{figure}
\begin{figure}[!htbp]\centering\includegraphics[width=0.9\textwidth]{FigS2_sensitivity_MLDL.pdf}
\caption{Sensitivity analyses for ML and DL combined, DL alone and kernel models. Points: pooled $\Delta z$; bars: 95\% CI; shaded band: confidence interval of the main analysis; diamonds: best method per dataset only.}\end{figure}

\clearpage
{\scriptsize
\setlength{\tabcolsep}{3pt}
\begin{longtable}{@{}p{0.6cm}p{3.0cm}p{1.3cm}p{0.6cm}p{0.6cm}p{2.0cm}p{0.8cm}p{0.8cm}p{0.9cm}p{0.7cm}p{0.9cm}p{0.6cm}p{0.6cm}@{}}
\caption{Included studies and audit ratings. Meta = contributed paired correlations; $k$ = number of estimates; families = method families compared with the baseline; tuning = symmetric (Sym) or favoring the new method (Asym); leakage = leakage risk; validation = design; GBLUP = GBLUP or rrBLUP baseline included; reporting = $n$, markers, $h^2$ and SE all reported (Full) or not; code and data = shared (including partial sharing).}\\
\toprule ID & Study & Group & Meta & $k$ & Families & Tuning & Leakage & Validation & GBLUP & Reporting & Code & Data \\ \midrule\endfirsthead
\toprule ID & Study & Group & Meta & $k$ & Families & Tuning & Leakage & Validation & GBLUP & Reporting & Code & Data \\ \midrule\endhead
""" + "\n".join(rows) + r"""
\bottomrule
\end{longtable}}

{\footnotesize
\begin{longtable}{@{}p{2.6cm}p{4.6cm}rrcp{2.6cm}r@{}}
\caption{All univariable meta-regression results (coefficients in $\Delta z$, cluster-robust 95\% CI and p values, unadjusted for multiple testing).}\\
\toprule Subset & Moderator & $k$ & Studies & Coef. & 95\% CI & $p$ \\ \midrule\endfirsthead
\toprule Subset & Moderator & $k$ & Studies & Coef. & 95\% CI & $p$ \\ \midrule\endhead
""" + "\n".join(s4) + r"""
\bottomrule
\end{longtable}}
\bibliographystyle{elsarticle-harv}\bibliography{refs}
\end{document}
"""
open(os.path.join(MS, "supplementary.tex"), "w", encoding="utf-8").write(tex)
print(len(rows), "studies;", len(s4), "moderator rows")
