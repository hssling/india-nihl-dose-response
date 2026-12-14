"""Pooled prevalence and exposed-vs-comparison odds ratio (protocol 8.5; sensitivity analyses 1-4, 9, 14 on prevalence).

Prevalence: cases_i ~ Binomial(n_i, ilogit(theta_i)), theta_i ~ N(mu, tau)   (random-effects logit-normal)
            reports pooled prevalence ilogit(mu), tau^2, I^2 (Higgins-Thompson typical within-study variance on the logit
            scale) and the 95% prediction interval ilogit(mu + tau * z).
Contrast:   exposed and comparison arms, logit p_ia = a_i + (lor + u_i) * exposed, u_i ~ N(0, tau_or)  (bivariate-free
            random-effects odds ratio with fixed study baselines a_i ~ N(0, 2.5)).
Subgroups:  sector group, definition, publication decade (each fitted separately).

Usage: python -I src/12_prevalence_contrast.py [--sa N]    (writes data_analysis/results/prevalence[_saN].json)
"""
import argparse
import csv
import json
import os

import jax
import numpy as np
import numpyro
import numpyro.distributions as dist
from numpyro.infer import MCMC, NUTS

numpyro.set_host_device_count(4)
HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.join(HERE, "..", "data_analysis")


def prev_model(n, y):
    mu = numpyro.sample("mu", dist.Normal(0, 2.5))
    tau = numpyro.sample("tau", dist.HalfNormal(1.0))
    with numpyro.plate("s", len(n)):
        th = numpyro.sample("th", dist.Normal(mu, tau))
        numpyro.sample("y", dist.Binomial(n, logits=th), obs=y)


def or_model(sid, ns, n, y, x):
    lor = numpyro.sample("lor", dist.Normal(0, 2.5))
    tau = numpyro.sample("tau_or", dist.HalfNormal(1.0))
    with numpyro.plate("s", ns):
        a = numpyro.sample("a", dist.Normal(0, 2.5))
        u = numpyro.sample("u", dist.Normal(0, 1))
    numpyro.sample("y", dist.Binomial(n, logits=a[sid] + (lor + tau * u[sid]) * x), obs=y)


def run(fn, seed=1, **kw):
    m = MCMC(NUTS(fn, target_accept_prob=0.95), num_warmup=1500, num_samples=1500, num_chains=4, progress_bar=False)
    m.run(jax.random.PRNGKey(seed), **kw)
    from numpyro.diagnostics import summary
    s = summary(m.get_samples(group_by_chain=True), group_by_chain=True)
    diag = {k: dict(rhat=float(np.max(v["r_hat"])), ess=float(np.min(v["n_eff"]))) for k, v in s.items()
            if k in ("mu", "tau", "lor", "tau_or")}
    return m.get_samples(), diag


def q(v):
    return [float(np.percentile(v, p)) for p in (50, 2.5, 97.5)]


def pool(rows, seed=1):
    n = np.array([int(r["n"]) for r in rows])
    y = np.array([int(r["cases"]) for r in rows])
    post, diag = run(prev_model, seed, n=n, y=y)
    ilogit = lambda z: 1 / (1 + np.exp(-z))
    mu, tau = np.asarray(post["mu"]), np.asarray(post["tau"])
    p = np.clip((y + 0.5) / (n + 1), 1e-6, 1 - 1e-6)
    w = 1 / (1 / (n * p * (1 - p)))   # inverse within-study variance of logit p
    s2 = (len(n) - 1) * w.sum() / (w.sum() ** 2 - (w ** 2).sum())
    pred = ilogit(mu + tau * np.random.default_rng(seed).standard_normal(len(mu)))
    return dict(k=len(n), n=int(n.sum()), cases=int(y.sum()), pooled_pct=[100 * x for x in q(ilogit(mu))],
                tau2=q(tau ** 2), I2_pct=q(100 * tau ** 2 / (tau ** 2 + s2)),
                prediction_95_pct=[100 * float(np.percentile(pred, 2.5)), 100 * float(np.percentile(pred, 97.5))],
                diagnostics=diag)


def sector_group(s):
    s = s.lower()
    for key, words in (("agriculture", ("agricultur", "tractor", "farm")),
                       ("mining/stone/quarry", ("mine", "mining", "quarry", "stone", "marble")),
                       ("textile/weaving", ("textile", "loom", "weav", "carpet", "jute", "ginning", "spinning")),
                       ("transport/traffic/airport", ("traffic", "airport", "driver", "tempo", "railway", "bus")),
                       ("military", ("military", "army", "air force", "navy", "defence"))):
        if any(w in s for w in words):
            return key
    return "manufacturing/other"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sa", type=int, default=None)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(os.path.join(SETS, "prevalence_set.csv"), encoding="utf-8")))
    ctr = list(csv.DictReader(open(os.path.join(SETS, "contrast_set.csv"), encoding="utf-8")))
    if a.sa == 1:
        rows = [r for r in rows if r["source_type"] != "abstract_only"]
    elif a.sa == 2:
        rows = [r for r in rows if r["source_type"] != "secondary_review"]
    elif a.sa == 3:
        rows = [r for r in rows if r["study_no"] != "42"]
    elif a.sa == 4:
        rows = [r for r in rows if "low_reliability" not in r["flags"]]
    elif a.sa == 8:
        rows = [r for r in rows if r["definition"] == "PTA"]
    elif a.sa == 9:
        rows = [r for r in rows if r["study_no"] not in ("14", "22")]
    elif a.sa == 10:   # high risk (rob_final.csv); studies 29-32 cannot be appraised and are dropped too
        high = {r["study_no"] for r in csv.DictReader(open(os.path.join(SETS, "rob_final.csv"), encoding="utf-8"))
                if r["high_risk_sa10"] == "HIGH"}
        rows = [r for r in rows if r["study_no"] not in high and r["source_type"] != "secondary_review"]
    elif a.sa == 14:
        rows = rows + [dict(study_no="P36408437", n="46", cases="13", definition="other", sector="tea factory",
                            year="2022", source_type="full_text", flags="")]
    keep = {r["study_no"] for r in rows}
    ctr = [r for r in ctr if r["study_no"] in keep]
    res = dict(mode="REAL", sa=a.sa, overall=pool(rows))
    if a.sa is None:
        res["subgroups"] = {}
        for name, fn in (("definition", lambda r: r["definition"]), ("sector", lambda r: sector_group(r["sector"])),
                         ("decade", lambda r: ("<2000" if int(r["year"]) < 2000 else
                                               f"{int(r['year']) // 10 * 10}s" if int(r["year"]) < 2020 else "2020s"))):
            groups = {}
            for r in rows:
                groups.setdefault(fn(r), []).append(r)
            res["subgroups"][name] = {g: (pool(v) if len(v) >= 3 else dict(k=len(v), note="fewer than 3 studies"))
                                      for g, v in sorted(groups.items())}
    sid, n, y, x = [], [], [], []
    for i, r in enumerate(ctr):
        sid += [i, i]
        n += [int(r["n_exp"]), int(r["n_ctrl"])]
        y += [int(r["cases_exp"]), int(r["cases_ctrl"])]
        x += [1, 0]
    post, diag = run(or_model, 1, sid=np.array(sid), ns=len(ctr), n=np.array(n), y=np.array(y), x=np.array(x))
    res["contrast"] = dict(k=len(ctr), OR=q(np.exp(np.asarray(post["lor"]))), tau_or=q(np.asarray(post["tau_or"])),
                           studies=[r["study_no"] for r in ctr], diagnostics=diag)
    os.makedirs(os.path.join(SETS, "results"), exist_ok=True)
    out = os.path.join(SETS, "results", f"prevalence{'' if a.sa is None else f'_sa{a.sa}'}.json")
    json.dump(res, open(out, "w"), indent=1)
    o = res["overall"]
    print(f"sa={a.sa} k={o['k']} pooled {o['pooled_pct'][0]:.1f}% ({o['pooled_pct'][1]:.1f}-{o['pooled_pct'][2]:.1f}) "
          f"I2 {o['I2_pct'][0]:.0f}% PI {o['prediction_95_pct'][0]:.0f}-{o['prediction_95_pct'][1]:.0f}% | "
          f"OR {res['contrast']['OR'][0]:.2f} ({res['contrast']['OR'][1]:.2f}-{res['contrast']['OR'][2]:.2f}) "
          f"k={res['contrast']['k']}")


if __name__ == "__main__":
    main()
