"""
metalib.py — three-level random-effects meta-analysis (REML) in Python.

Model (Konstantopoulos 2011; Cheung 2014), as in metafor::rma.mv(yi, vi, mods, random = ~1|study/dataset):
    y_ijk = x_ijk' beta + u_i + w_ij + e_ijk
    u_i ~ N(0, s2_study), w_ij ~ N(0, s2_dataset), e_ijk ~ N(0, v_ijk)  (v known)
Estimation: REML; fixed effects by GLS; cluster-robust (CR1, clustered by study) SEs with df = m - p
(Hedges, Tipton & Johnson 2010 idea; final paper numbers should be cross-checked with
metafor + clubSandwich CR2 using analysis/meta_analysis.R).
"""
import numpy as np
import pandas as pd
from scipy import optimize, stats


class ThreeLevelResult:
    def __init__(self, **kw):
        self.__dict__.update(kw)

    def table(self):
        return pd.DataFrame({
            "term": self.terms, "estimate": self.beta, "se_model": self.se_model,
            "ci_lb_model": self.beta - 1.96 * self.se_model, "ci_ub_model": self.beta + 1.96 * self.se_model,
            "p_model": 2 * stats.norm.sf(np.abs(self.beta / self.se_model)),
            "se_robust": self.se_rob, "df_robust": self.df_rob,
            "ci_lb_robust": self.beta - stats.t.ppf(.975, self.df_rob) * self.se_rob,
            "ci_ub_robust": self.beta + stats.t.ppf(.975, self.df_rob) * self.se_rob,
            "p_robust": 2 * stats.t.sf(np.abs(self.beta / self.se_rob), self.df_rob),
        })


def _blocks(study, dataset):
    """indices per study, and dataset-membership matrices per study"""
    out = []
    for s in pd.unique(study):
        idx = np.where(study == s)[0]
        d = dataset[idx]
        levels = pd.unique(d)
        Z = (d[:, None] == levels[None, :]).astype(float)
        out.append((idx, Z))
    return out


def fit_3level(y, v, X, study, dataset, terms=None, init=None):
    y = np.asarray(y, float); v = np.asarray(v, float); X = np.asarray(X, float)
    if X.ndim == 1:
        X = X[:, None]
    study = np.asarray(study).astype(str); dataset = np.asarray(dataset).astype(str)
    n, p = X.shape
    blocks = _blocks(study, dataset)
    m = len(blocks)

    # Woodbury: V_i = D_i + B_i B_i',  B_i = [sqrt(s2s)*1, sqrt(s2d)*Z_i]
    #   V_i^-1 A = D^-1 A - D^-1 B (I + B'D^-1 B)^-1 B' D^-1 A ;  log|V_i| = sum log v + log|I + B'D^-1 B|
    pre = []
    for idx, Z in blocks:
        U = np.hstack([np.ones((len(idx), 1)), Z])
        pre.append((idx, U, 1.0 / v[idx], X[idx], y[idx], np.log(v[idx]).sum()))

    def winv_apply(U, dinv, scale, A, Mc):
        B = U * scale
        DA = A * dinv[:, None] if A.ndim == 2 else A * dinv
        BtDA = B.T @ DA
        sol = np.linalg.solve(Mc, BtDA)
        DB = B * dinv[:, None]
        return DA - DB @ sol

    def pieces(theta):
        s2s, s2d = np.exp(theta)
        XtWX = np.zeros((p, p)); XtWy = np.zeros(p); logdet = 0.0; cache = []
        for idx, U, dinv, Xi, yi, ldD in pre:
            scale = np.concatenate([[np.sqrt(s2s)], np.full(U.shape[1] - 1, np.sqrt(s2d))])
            B = U * scale
            Mc = np.eye(B.shape[1]) + (B * dinv[:, None]).T @ B
            sign, ldM = np.linalg.slogdet(Mc)
            logdet += ldD + ldM
            WX = winv_apply(U, dinv, scale, Xi, Mc)
            XtWX += Xi.T @ WX; XtWy += WX.T @ yi
            cache.append((idx, U, dinv, scale, Mc))
        return XtWX, XtWy, logdet, cache

    def quad(cache, beta):
        q = 0.0
        for idx, U, dinv, scale, Mc in cache:
            r = y[idx] - X[idx] @ beta
            q += r @ winv_apply(U, dinv, scale, r, Mc)
        return q

    def negreml(theta):
        try:
            XtWX, XtWy, logdet, cache = pieces(theta)
            beta = np.linalg.solve(XtWX, XtWy)
            sign, ld2 = np.linalg.slogdet(XtWX)
            return 0.5 * (logdet + ld2 + quad(cache, beta))
        except np.linalg.LinAlgError:
            return 1e12

    if init is None:
        init = np.log([max(np.var(y) / 3, 1e-4)] * 2)
    best = None
    for start in [init, np.log([1e-3, 1e-3]), np.log([1e-2, 1e-4]), np.log([1e-4, 1e-2])]:
        r = optimize.minimize(negreml, start, method="L-BFGS-B", bounds=[(-25, 3), (-25, 3)])
        if best is None or r.fun < best.fun:
            best = r
    theta = best.x
    s2s, s2d = np.exp(theta)
    XtWX, XtWy, logdet, cache = pieces(theta)
    B = np.linalg.inv(XtWX)
    beta = B @ XtWy
    se_model = np.sqrt(np.diag(B))
    # CR1 cluster-robust
    meat = np.zeros((p, p))
    for idx, U, dinv, scale, Mc in cache:
        e = y[idx] - X[idx] @ beta
        g = X[idx].T @ winv_apply(U, dinv, scale, e, Mc)
        meat += np.outer(g, g)
    df_rob = max(m - p, 1)
    Vrob = B @ meat @ B * (m / df_rob)
    se_rob = np.sqrt(np.diag(Vrob))
    # heterogeneity (Cheung 2014 typical within variance)
    w = 1 / v
    vtyp = (len(w) - 1) * w.sum() / (w.sum() ** 2 - (w ** 2).sum())
    tot = s2s + s2d + vtyp
    # Cochran-type Q_E
    QE = 0.0
    for idx, Z in blocks:
        e = y[idx] - X[idx] @ beta
        QE += np.sum(e ** 2 / v[idx])
    return ThreeLevelResult(
        terms=terms or [f"b{i}" for i in range(p)], beta=beta, se_model=se_model, se_rob=se_rob,
        df_rob=df_rob, vcov_model=B, vcov_rob=Vrob, s2_study=s2s, s2_dataset=s2d, v_typical=vtyp,
        I2_study=s2s / tot, I2_dataset=s2d / tot, I2_total=(s2s + s2d) / tot,
        QE=QE, QE_df=n - p, QE_p=stats.chi2.sf(QE, n - p),
        k=n, m_studies=m, n_datasets=len(pd.unique(np.char.add(study, np.char.add("|", dataset)))),
        converged=best.success, negreml=best.fun)


def pooled(y, v, study, dataset):
    """intercept-only three-level model + 95% CI (robust) + 95% prediction interval"""
    r = fit_3level(y, v, np.ones(len(y)), study, dataset, terms=["intercept"])
    b, se, df = r.beta[0], r.se_rob[0], r.df_rob
    tcrit = stats.t.ppf(.975, df)
    pi_sd = np.sqrt(r.se_rob[0] ** 2 + r.s2_study + r.s2_dataset)
    r.summary = dict(k=r.k, m_studies=r.m_studies, n_datasets=r.n_datasets, est=b,
                     se_model=r.se_model[0], se_robust=se, df=df,
                     ci_lb=b - tcrit * se, ci_ub=b + tcrit * se,
                     p_robust=2 * stats.t.sf(abs(b / se), df),
                     pi_lb=b - tcrit * pi_sd, pi_ub=b + tcrit * pi_sd,
                     s2_study=r.s2_study, s2_dataset=r.s2_dataset,
                     I2_study=r.I2_study, I2_dataset=r.I2_dataset, I2_total=r.I2_total,
                     QE=r.QE, QE_p=r.QE_p)
    return r


def z_to_dr(dz, r0):
    """translate a Fisher-z difference into an r difference at baseline accuracy r0"""
    return np.tanh(np.arctanh(r0) + dz) - r0
