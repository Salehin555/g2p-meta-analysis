"""06_extra_moderators.py — paper type (new-method paper vs benchmark/application) as a moderator of ML/DL gains."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metalib import fit_3level, pooled
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = pd.read_csv(os.path.join(BASE, "analysis", "data", "effects_meta.csv"))
m = M[~M.extra_info_contrast & M.family2.isin(["Classical ML", "Deep learning"])].copy()
m["newmethod"] = m.paper_type.fillna("").str.contains("method").astype(float)
rows = []
for lab, d in [("ML + DL", m), ("Deep learning", m[m.family2 == "Deep learning"]), ("Classical ML", m[m.family2 == "Classical ML"])]:
    X = np.column_stack([np.ones(len(d)), d.newmethod])
    f = fit_3level(d.yi, d.vi, X, d.pid, d.dataset_key, terms=["b0", "newmethod"]); t = f.table().iloc[1]
    s0 = pooled(d[d.newmethod == 0].yi, d[d.newmethod == 0].vi, d[d.newmethod == 0].pid, d[d.newmethod == 0].dataset_key).summary
    s1 = pooled(d[d.newmethod == 1].yi, d[d.newmethod == 1].vi, d[d.newmethod == 1].pid, d[d.newmethod == 1].dataset_key).summary
    rows.append(dict(subset=lab, studies_new=d[d.newmethod == 1].pid.nunique(), est_new=s1["est"], ci_new=(s1["ci_lb"], s1["ci_ub"]),
                     studies_other=d[d.newmethod == 0].pid.nunique(), est_other=s0["est"], ci_other=(s0["ci_lb"], s0["ci_ub"]),
                     diff=t.estimate, p=t.p_robust))
out = pd.DataFrame(rows); out.to_csv(os.path.join(BASE, "analysis", "results", "RQ3_paper_type.csv"), index=False)
pd.set_option("display.width", 200); print(out.round(3).to_string())
