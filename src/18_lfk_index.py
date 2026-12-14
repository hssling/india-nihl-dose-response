"""LFK index for the prevalence set (protocol 8.6; exploratory).

A line-by-line port of lfkindex() in the R package metasens (Schwarzer G, Rucker G; source
https://github.com/cran/metasens/blob/master/R/lfkindex.R, read 14 December 2026), which implements
Furuya-Kanamori L, Barendregt JJ, Doi SAR. Int J Evid Based Healthc 2018;16:195-203.
Note: Schwarzer, Rucker & Semaca (Res Synth Methods 2024) found the LFK index does not reliably detect
small-study effects, so it is reported as exploratory only, as the protocol already said.

Effect: logit prevalence with 0.5 continuity correction, (cases+0.5)/(n+1); variance 1/(y+0.5) + 1/(n-y+0.5).
Interpretation (metasens): |LFK| <= 1 no asymmetry, <= 2 minor, > 2 major.
"""
import csv, json, math, os, sys
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
DA = os.path.join(HERE, "..", "data_analysis")


def lfk(TE, seTE):
    o = sorted(range(len(TE)), key=lambda i: TE[i])          # o <- order(TE)
    TE = [TE[i] for i in o]; var = [seTE[i] ** 2 for i in o]
    N = [100 * max(var) / v for v in var]                     # N <- 100 * max(varTE) / varTE
    mid = [N[0] / 2]
    for i in range(1, len(TE)):
        mid.append(mid[-1] + (N[i - 1] + N[i]) / 2)
    pct = [(m - 0.5) / sum(N) for m in mid]                   # (MidRank - 0.5) / sum(N)
    z = [NormalDist().inv_cdf(p) for p in pct]
    j = min(range(len(z)), key=lambda i: abs(z[i]))           # which.min(abs.zscore): first on ties
    d = [t - TE[j] for t in TE]
    slope = (max(z) - min(z)) / (max(d) - min(d))
    val = 5 / (2 * len(TE)) * sum(zi + slope * di for zi, di in zip(z, d))
    interp = "no asymmetry" if abs(val) <= 1 else "minor asymmetry" if abs(val) <= 2 else "major asymmetry"
    return val, interp


def effects(rows):
    te, se = [], []
    for r in rows:
        n, y = float(r["n"]), float(r["cases"])
        te.append(math.log((y + 0.5) / (n - y + 0.5)))
        se.append(math.sqrt(1 / (y + 0.5) + 1 / (n - y + 0.5)))
    return te, se


def main():
    rows = list(csv.DictReader(open(os.path.join(DA, "prevalence_set.csv"), encoding="utf-8")))
    high = set()
    rob = os.path.join(DA, "rob_final.csv")
    if os.path.exists(rob):
        high = {r["study_no"] for r in csv.DictReader(open(rob, encoding="utf-8")) if r["high_risk_sa10"] == "HIGH"}
    out = {}
    for name, rs in [("all", rows),
                     ("sa10_low_risk_only", [r for r in rows if r["study_no"] not in high and r["source_type"] != "secondary_review"])]:
        v, i = lfk(*effects(rs))
        out[name] = dict(k=len(rs), lfk=round(v, 3), interpretation=i)
        print(f"{name}: k={len(rs)} LFK {v:.2f} ({i})")
    json.dump(out, open(os.path.join(DA, "results", "lfk_prevalence.json"), "w"), indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--example":   # metasens help example (Furuya-Kanamori 2018 pain data)
        print(lfk([-4.270, -1.710, -0.580, -0.190, 0.000], [math.sqrt(v) for v in [0.158, 0.076, 0.018, 0.022, 0.040]]))
    else:
        main()
