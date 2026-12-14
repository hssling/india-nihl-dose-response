"""Bayesian hierarchical binomial-logistic dose-response models (protocol 8.1-8.3, sensitivity analyses 6, 11, 12).

  logit p_ij = a_i + b (L_ij - 85) + g[definition_ij]          a_i ~ N(mu, tau)   (primary)
  split:       a_i + b_w (L_ij - Lbar_i) + b_b (Lbar_i - 85) + g[def]
  years:       a_i + b_y (years_ij - 10) + g[def]
  NIL:         a_i + b_n (NIL_ij - 95) + g[def]     NIL = L + 10 log10(years); 95 = 85 dB(A) for 10 years

Priors (protocol): mu ~ N(0, 2.5); b ~ N(0, 0.25); g ~ N(0, 1); tau ~ HalfNormal(1); `--prior-scale` multiplies all.
Reference definition = PTA (0.5-4 kHz), so contrasts are for the PTA definition at a = mu (a typical study).

SAFETY: by default the script runs on SIMULATED outcomes (real structure, cases drawn from known parameters) and checks
that the parameters are recovered. Real outcomes are used only with --real.

Usage: python -I src/11_dose_response_model.py [--real] [--model primary|split|years|nil] [--random-slopes]
                                              [--latent-L] [--prior-scale 1.0] [--seed 1]
"""
import argparse
import csv
import json
import os

import jax
import jax.numpy as jnp
import numpy as np
import numpyro
import numpyro.distributions as dist
from numpyro.infer import MCMC, NUTS

numpyro.set_host_device_count(4)
HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.join(HERE, "..", "data_analysis")
DEFS = ["PTA", "HF", "other"]


SA_DESC = {   # protocol section 9 (+14, 15 added 2026-12-14). 6, 11, 12 are model options, 10 needs risk-of-bias data.
    1: "drop abstract-only rows", 3: "drop OCR-scanned study 42", 4: "drop low-reliability rows",
    5: "studies with >=2 noise levels only", 10: "drop high risk of bias (rob_final.csv)", 7: "add single-bound rows at their bound", 8: "PTA definition only",
    9: "drop military (14) and BERA-only (22)", 14: "add tea pilot P36408437 (possible overlap)",
    15: "study 43 arithmetic-average noise (79.3 / 90.2 dB)",
}


def apply_sa(rows, sa, model):
    if sa is None:
        return rows
    key = "L" if model in ("primary", "split") else "years"
    if sa == 1:
        rows = [r for r in rows if r["source_type"] != "abstract_only"]
    elif sa == 3:
        rows = [r for r in rows if r["study_no"] != "42"]
    elif sa == 4:
        rows = [r for r in rows if "low_reliability" not in r["flags"]]
    elif sa == 5:
        lv = {}
        for r in rows:
            lv.setdefault(r["study_no"], set()).add(r[key])
        rows = [r for r in rows if len(lv[r["study_no"]]) >= 2]
    elif sa == 7 and model in ("primary", "split"):
        extra = list(csv.DictReader(open(os.path.join(SETS, "dose_set_single_bound.csv"), encoding="utf-8")))
        for r in extra:
            r["L_low"] = r["L_high"] = ""
        rows = rows + extra
    elif sa == 8:
        rows = [r for r in rows if r["definition"] == "PTA"]
    elif sa == 9:
        rows = [r for r in rows if r["study_no"] not in ("14", "22")]
    elif sa == 14 and model in ("primary", "split"):   # pilot rows with a measured Leq8h (CTC room, packing room)
        m = os.path.join(SETS, "..", "data_extraction", "extraction_master_v2.csv")
        for r in csv.DictReader(open(m, encoding="utf-8")):
            if r["study_no"] == "P36408437" and r["n_hl"] and r["noise_mean_dBA"]:
                rows = rows + [dict(study_no=r["study_no"], n=r["n"], cases=r["n_hl"], definition="other",
                                    L=r["noise_mean_dBA"], L_low=r["noise_low_dBA"], L_high=r["noise_high_dBA"])]
    elif sa == 10:   # drop studies at high risk on noise measurement or audiometric conditions (rob_final.csv)
        rob = os.path.join(SETS, "rob_final.csv")
        high = {r["study_no"] for r in csv.DictReader(open(rob, encoding="utf-8")) if r["high_risk_sa10"] == "HIGH"}
        rows = [r for r in rows if r["study_no"] not in high]
    elif sa == 15 and model in ("primary", "split"):
        new = {"Saw mill": "79.3", "Printing press": "90.2"}
        rows = [dict(r, L=next((v for k, v in new.items() if r["group"].startswith(k)), r["L"]), L_low="", L_high="")
                if r["study_no"] == "43" else r for r in rows]
    return rows


def load(model, sa=None, drop=None):
    name = "years_set.csv" if model in ("years", "nil") else "dose_set.csv"
    rows = list(csv.DictReader(open(os.path.join(SETS, name), encoding="utf-8")))
    rows = [r for r in apply_sa(rows, sa, model) if r["study_no"] != drop]
    if model == "nil":
        rows = [r for r in rows if r["NIL"]]
    studies = sorted({r["study_no"] for r in rows})
    sid = np.array([studies.index(r["study_no"]) for r in rows])
    d = dict(sid=sid, n_study=len(studies), studies=studies,
             n=np.array([int(r["n"]) for r in rows]), cases=np.array([int(r["cases"]) for r in rows]),
             dfn=np.array([DEFS.index(r["definition"]) for r in rows]))
    if model in ("primary", "split"):
        d["x"] = np.array([float(r["L"]) for r in rows]) - 85
        lo = [float(r["L_low"]) if r["L_low"] else float(r["L"]) for r in rows]
        hi = [float(r["L_high"]) if r["L_high"] else float(r["L"]) for r in rows]
        d["lo"], d["hi"] = np.array(lo) - 85, np.array(hi) - 85
    elif model == "years":
        d["x"] = np.array([float(r["years"]) for r in rows]) - 10
    else:
        d["x"] = np.array([float(r["NIL"]) for r in rows]) - 95
    return d


def model_fn(d, cases=None, split=False, random_slopes=False, latent=False, ps=1.0):
    mu = numpyro.sample("mu", dist.Normal(0, 2.5 * ps))
    tau = numpyro.sample("tau", dist.HalfNormal(1.0 * ps))
    b = numpyro.sample("b", dist.Normal(0, 0.25 * ps))
    g = jnp.concatenate([jnp.zeros(1), numpyro.sample("g", dist.Normal(0, 1.0 * ps).expand([2]))])
    with numpyro.plate("study", d["n_study"]):
        a = numpyro.sample("a", dist.Normal(mu, tau))
    x = d["x"]
    if latent:
        width = jnp.maximum(d["hi"] - d["lo"], 1e-6)
        u = numpyro.sample("u", dist.Uniform(0, 1).expand([len(x)]))
        x = jnp.where(d["hi"] > d["lo"], d["lo"] + u * width, x)
    if split:
        bb = numpyro.sample("b_between", dist.Normal(0, 0.25 * ps))
        xbar = jax.ops.segment_sum(x * d["n"], d["sid"], d["n_study"]) / jax.ops.segment_sum(d["n"] * 1.0, d["sid"], d["n_study"])
        eta = a[d["sid"]] + b * (x - xbar[d["sid"]]) + bb * xbar[d["sid"]] + g[d["dfn"]]
    elif random_slopes:
        sigma_b = numpyro.sample("sigma_b", dist.HalfNormal(0.25 * ps))
        with numpyro.plate("study_slope", d["n_study"]):
            bi = numpyro.sample("b_i", dist.Normal(b, sigma_b))
        eta = a[d["sid"]] + bi[d["sid"]] * x + g[d["dfn"]]
    else:
        eta = a[d["sid"]] + b * x + g[d["dfn"]]
    numpyro.sample("y", dist.Binomial(d["n"], logits=eta), obs=cases)


def fit(d, cases, seed, **kw):
    k = NUTS(model_fn, target_accept_prob=0.95)
    m = MCMC(k, num_warmup=1500, num_samples=1500, num_chains=4, progress_bar=False)
    m.run(jax.random.PRNGKey(seed), d, cases=cases, **kw)
    return m


def diagnostics(m, names):
    from numpyro.diagnostics import summary
    s = summary(m.get_samples(group_by_chain=True), group_by_chain=True)
    return {k: dict(rhat=float(np.max(s[k]["r_hat"])), ess=float(np.min(s[k]["n_eff"]))) for k in names if k in s}


def contrasts(post, model):
    ilogit = lambda z: 1 / (1 + np.exp(-z))
    mu, b = np.asarray(post["mu"]), np.asarray(post["b"])
    out = {}
    if model in ("primary", "split"):
        for hi, lo in ((90, 85), (85, 80)):
            diff = ilogit(mu + b * (hi - 85)) - ilogit(mu + b * (lo - 85))
            out[f"p{hi}-p{lo}"] = dict(median=float(np.median(diff)), lo=float(np.percentile(diff, 2.5)),
                                       hi=float(np.percentile(diff, 97.5)), p_gt_5pp=float(np.mean(diff > 0.05)))
    if model == "nil":
        for yrs in (10, 20):
            for hi, lo in ((90, 85), (85, 80)):
                xh, xl = hi + 10 * np.log10(yrs) - 95, lo + 10 * np.log10(yrs) - 95
                diff = ilogit(mu + b * xh) - ilogit(mu + b * xl)
                out[f"p{hi}-p{lo}@{yrs}y"] = dict(median=float(np.median(diff)), lo=float(np.percentile(diff, 2.5)),
                                                  hi=float(np.percentile(diff, 97.5)), p_gt_5pp=float(np.mean(diff > 0.05)))
    return out


def summarise(post):
    q = lambda v: [float(np.percentile(v, p)) for p in (50, 2.5, 97.5)]
    s = {k: q(np.asarray(post[k])) for k in ("mu", "tau", "b") if k in post}
    if "b_between" in post:
        s["b_between"] = q(np.asarray(post["b_between"]))
    if "sigma_b" in post:
        s["sigma_b"] = q(np.asarray(post["sigma_b"]))
    s["OR_per_dB"] = q(np.exp(np.asarray(post["b"])))
    s["P_b_gt_0"] = float(np.mean(np.asarray(post["b"]) > 0))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--model", default="primary", choices=["primary", "split", "years", "nil"])
    ap.add_argument("--random-slopes", action="store_true")
    ap.add_argument("--latent-L", action="store_true")
    ap.add_argument("--prior-scale", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sa", type=int, default=None, help="data sensitivity analysis number (see SA_DESC)")
    ap.add_argument("--drop-study", default=None, help="leave one study out (SA13)")
    a = ap.parse_args()
    d = load(a.model, a.sa, a.drop_study)
    kw = dict(split=a.model == "split", random_slopes=a.random_slopes, latent=a.latent_L, ps=a.prior_scale)
    truth = None
    if a.real:
        cases = d["cases"]
    else:   # simulate from known parameters on the real structure
        rng = np.random.default_rng(a.seed + 100)
        truth = dict(mu=-0.3, tau=0.8, b=0.08 if a.model != "years" else 0.06, g=[0.4, 0.2])
        alpha = rng.normal(truth["mu"], truth["tau"], d["n_study"])
        eta = alpha[d["sid"]] + truth["b"] * d["x"] + np.array([0] + truth["g"])[d["dfn"]]
        cases = rng.binomial(d["n"], 1 / (1 + np.exp(-eta)))
    m = fit(d, cases, a.seed, **kw)
    post = m.get_samples()
    res = dict(mode="REAL" if a.real else "SIMULATED", model=a.model, options=vars(a), n_rows=len(d["n"]),
               n_studies=d["n_study"], summary=summarise(post), contrasts=contrasts(post, a.model),
               diagnostics=diagnostics(m, ["mu", "tau", "b", "g", "b_between", "sigma_b"]), truth=truth)
    tag = f"{'real' if a.real else 'sim'}_{a.model}{'_rs' if a.random_slopes else ''}{'_latent' if a.latent_L else ''}" \
          f"{'' if a.prior_scale == 1 else f'_ps{a.prior_scale:g}'}{'' if a.sa is None else f'_sa{a.sa}'}" \
          f"{'' if a.drop_study is None else f'_loo{a.drop_study}'}"
    os.makedirs(os.path.join(SETS, "results"), exist_ok=True)
    json.dump(res, open(os.path.join(SETS, "results", f"{tag}.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("mode", "model", "n_rows", "n_studies", "summary", "diagnostics", "truth")}, indent=1))


if __name__ == "__main__":
    main()
