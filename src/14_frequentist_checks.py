"""Frequentist cross-checks (protocol 8.1, 8.6) without extra packages (numpy/scipy only).

1. Random-intercept binomial GLMM by maximum likelihood with adaptive Gauss-Hermite quadrature (as lme4 glmer,
   nAGQ = 25): noise slope and years slope.
2. DerSimonian-Laird random-effects odds ratio for the contrast set, with Egger's regression test.
3. Exploratory Egger-type test on logit prevalence (prevalence set); funnel plots saved as PNG.
"""
import csv
import os

import numpy as np
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.join(HERE, "..", "data_analysis")
GH_X, GH_W = np.polynomial.hermite.hermgauss(30)
DEFS = ["PTA", "HF", "other"]


def rows(name):
    return list(csv.DictReader(open(os.path.join(SETS, name), encoding="utf-8")))


def glmm(data, xkey, centre, K=25):
    """Random-intercept logistic GLMM by adaptive Gauss-Hermite quadrature (as lme4 glmer with nAGQ = K)."""
    sid = sorted({r["study_no"] for r in data})
    s = np.array([sid.index(r["study_no"]) for r in data])
    n = np.array([float(r["n"]) for r in data]); y = np.array([float(r["cases"]) for r in data])
    x = np.array([float(r[xkey]) for r in data]) - centre
    D = np.array([[r["definition"] == "HF", r["definition"] == "other"] for r in data], float)
    X, W = np.polynomial.hermite.hermgauss(K)
    S = len(sid)

    def nll(t):
        mu, b, g1, g2, ls = t
        tau = np.exp(ls)
        off = b * x + D @ np.array([g1, g2])
        u = np.zeros(S)                                    # mode of the study effect, by Newton steps
        for _ in range(50):
            p = special.expit(mu + u[s] + off)
            g = np.bincount(s, y - n * p, S) - u / tau ** 2
            h = np.bincount(s, n * p * (1 - p), S) + 1 / tau ** 2
            step = g / h
            u += step
            if np.max(np.abs(step)) < 1e-10:
                break
        p = special.expit(mu + u[s] + off)
        sd = 1 / np.sqrt(np.bincount(s, n * p * (1 - p), S) + 1 / tau ** 2)
        nodes = u[:, None] + np.sqrt(2) * sd[:, None] * X[None, :]          # S x K
        eta = mu + nodes[s] + off[:, None]
        ll = y[:, None] * eta - n[:, None] * np.logaddexp(0, eta)
        per = np.zeros((S, K))
        np.add.at(per, s, ll)
        per += stats.norm.logpdf(nodes, 0, tau) + X[None, :] ** 2 + np.log(np.sqrt(2) * sd)[:, None]
        return -np.sum(special.logsumexp(per + np.log(W)[None, :], axis=1))

    r = optimize.minimize(nll, np.array([0, 0.05, 0, 0, 0]), method="BFGS")
    r = optimize.minimize(nll, r.x, method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=40000))
    gnorm = float(np.max(np.abs(optimize.approx_fprime(r.x, nll, 1e-6))))
    h = optimize.approx_fprime(r.x, lambda t: optimize.approx_fprime(t, nll, 1e-5), 1e-5)
    se = np.sqrt(np.diag(np.linalg.inv((h + h.T) / 2)))
    return r.x, se, S, len(data), gnorm


def egger(yi, vi):
    sei = np.sqrt(vi)
    res = stats.linregress(1 / sei, yi / sei)
    t = res.intercept / res.intercept_stderr
    return t, 2 * stats.t.sf(abs(t), len(yi) - 2)


def dl(yi, vi):
    w = 1 / vi
    fe = np.sum(w * yi) / w.sum()
    q = np.sum(w * (yi - fe) ** 2)
    tau2 = max(0, (q - (len(yi) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (vi + tau2)
    m = np.sum(ws * yi) / ws.sum()
    se = np.sqrt(1 / ws.sum())
    return m, se, max(0, (q - (len(yi) - 1)) / q) * 100 if q > 0 else 0


def main():
    out = []
    t, se, k, nr, ok = glmm(rows("dose_set.csv"), "L", 85)
    out.append(f"GLMM noise slope: b = {t[1]:.3f} (95% CI {t[1] - 1.96 * se[1]:.3f} to {t[1] + 1.96 * se[1]:.3f}), "
               f"OR per dB {np.exp(t[1]):.3f}; tau = {np.exp(t[4]):.2f}; {k} studies, {nr} rows; max |gradient| {ok:.1e}")
    t, se, k, nr, ok = glmm(rows("years_set.csv"), "years", 10)
    out.append(f"GLMM years slope: b = {t[1]:.3f} (95% CI {t[1] - 1.96 * se[1]:.3f} to {t[1] + 1.96 * se[1]:.3f}) per "
               f"year; {k} studies, {nr} rows; max |gradient| {ok:.1e}")
    cs = rows("contrast_set.csv")
    a = np.array([float(r["cases_exp"]) for r in cs]); b = np.array([float(r["n_exp"]) for r in cs]) - a
    c = np.array([float(r["cases_ctrl"]) for r in cs]); d = np.array([float(r["n_ctrl"]) for r in cs]) - c
    z = (a == 0) | (b == 0) | (c == 0) | (d == 0)
    a, b, c, d = [v + 0.5 * z for v in (a, b, c, d)]
    yi, vi = np.log(a * d / (b * c)), 1 / a + 1 / b + 1 / c + 1 / d
    m, s, i2 = dl(yi, vi)
    et, ep = egger(yi, vi)
    out.append(f"Contrast set (DerSimonian-Laird): OR {np.exp(m):.2f} ({np.exp(m - 1.96 * s):.2f} to "
               f"{np.exp(m + 1.96 * s):.2f}), I2 {i2:.0f}%, k = {len(yi)}; Egger t = {et:.2f}, p = {ep:.3f}")
    p = rows("prevalence_set.csv")
    x = np.array([float(r["cases"]) for r in p]); n = np.array([float(r["n"]) for r in p])
    zz = (x == 0) | (x == n)
    x, n = x + 0.5 * zz, n + 1.0 * zz
    yp, vp = np.log(x / (n - x)), 1 / x + 1 / (n - x)
    m, s, i2 = dl(yp, vp)
    et, ep = egger(yp, vp)
    out.append(f"Prevalence set (exploratory): DL pooled {100 * special.expit(m):.1f}%, I2 {i2:.0f}%, k = {len(yp)}; "
               f"Egger-type t = {et:.2f}, p = {ep:.3f}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        for name, yy, vv, lab in (("contrast", yi, vi, "log odds ratio, exposed vs comparison"),
                                  ("prevalence", yp, vp, "logit prevalence")):
            mm = dl(yy, vv)[0]
            se_ = np.sqrt(vv)
            fig, ax = plt.subplots(figsize=(5.5, 4.5), dpi=200)
            ax.scatter(yy, se_, s=18, color="#1f4e79")
            g = np.linspace(0, se_.max() * 1.05, 50)
            ax.plot(mm - 1.96 * g, g, "--", color="grey", lw=0.8); ax.plot(mm + 1.96 * g, g, "--", color="grey", lw=0.8)
            ax.axvline(mm, color="grey", lw=0.8)
            ax.invert_yaxis(); ax.set_xlabel(lab); ax.set_ylabel("standard error")
            ax.spines[["top", "right"]].set_visible(False)
            fig.tight_layout(); fig.savefig(os.path.join(SETS, "results", f"funnel_{name}.png")); plt.close(fig)
    except ImportError:
        out.append("(matplotlib not available: funnel plots not drawn)")
    os.makedirs(os.path.join(SETS, "results"), exist_ok=True)
    open(os.path.join(SETS, "results", "frequentist_checks.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
