"""Manuscript figures. Refits the main noise and years models with the same seed as the reported fits
(src/11, seed 1), so curves match the reported estimates; checks that they do.
Fig 1 PRISMA flow; Fig 2 noise dose-response; Fig 3 years of exposure; Fig 4 study prevalences (forest)."""
import csv, importlib.util, json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DA = os.path.join(ROOT, "data_analysis")
FIG = os.path.join(ROOT, "manuscript", "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
ilogit = lambda z: 1 / (1 + np.exp(-z))
spec = importlib.util.spec_from_file_location("m11", os.path.join(HERE, "11_dose_response_model.py"))
m11 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m11)


def curve_fig(model, xlab, xgrid, centre, fname, title, xtrans=lambda v: v):
    d = m11.load(model)
    post = m11.fit(d, d["cases"], 1).get_samples()
    mu, b = np.asarray(post["mu"]), np.asarray(post["b"])
    rep = json.load(open(os.path.join(DA, "results", f"real_{model}.json"), encoding="utf-8"))["summary"]["b"][0]
    assert abs(float(np.median(b)) - rep) < 1e-6, (np.median(b), rep)   # same posterior as reported
    rows = list(csv.DictReader(open(os.path.join(DA, "years_set.csv" if model == "years" else "dose_set.csv"), encoding="utf-8")))
    xs = [float(r["years" if model == "years" else "L"]) for r in rows]
    fig, ax = plt.subplots(figsize=(6.3, 4.2), dpi=300)
    studies = sorted({r["study_no"] for r in rows})
    cmap = plt.get_cmap("tab20")
    for k, s in enumerate(studies):
        pts = sorted((x, int(r["cases"]) / int(r["n"]), int(r["n"])) for x, r in zip(xs, rows) if r["study_no"] == s)
        c = cmap(k % 20)
        ax.plot([p[0] for p in pts], [100 * p[1] for p in pts], "-", color=c, lw=0.6, alpha=0.6)
        ax.scatter([p[0] for p in pts], [100 * p[1] for p in pts], s=[max(6, p[2] / 4) for p in pts], color=c,
                   alpha=0.55, edgecolor="none")
    eta = mu[:, None] + b[:, None] * (np.asarray(xgrid)[None, :] - centre)
    p = 100 * ilogit(eta)
    ax.fill_between(xgrid, np.percentile(p, 2.5, 0), np.percentile(p, 97.5, 0), color="0.2", alpha=0.18, lw=0)
    ax.plot(xgrid, np.median(p, 0), color="black", lw=2)
    ax.set_xlabel(xlab); ax.set_ylabel("Hearing-loss prevalence (%)"); ax.set_ylim(0, 102)
    ax.set_title(title, loc="left", fontsize=9)
    ax.text(0.01, -0.2, "Points: study groups (area proportional to n; lines join groups of the same study). Black line and band:\n"
            "posterior median and 95% credible interval for a typical study using the pure-tone-average definition.",
            transform=ax.transAxes, fontsize=7, va="top")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, fname)); plt.close(fig)
    return np.median(p, 0), xgrid


def prisma():
    fig, ax = plt.subplots(figsize=(6.5, 6.2), dpi=300); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(2.0, 10.1)
    def box(x, y, w, h, t):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc="white", ec="black", lw=0.8))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=7.2, wrap=True)
    def arrow(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=0.8))
    # Europe PMC: 2,022 hits; before screening, 81 were already in the PubMed set, 1,383 had no noise/hearing term in the
    # title and 504 had no Indian place in title, abstract or affiliation (rule-based filter, logged in DEVIATIONS.md),
    # leaving 54. Crossref: first 100 results of each of four queries, 371 unique.
    box(0.2, 8.4, 5.6, 1.3, "Records identified (searched 13 December 2026)\nPubMed 139; Europe PMC 2,022; Crossref 371;\n"
        "reference list of Basu et al. 2022: 21 (total 2,553)")
    box(6.3, 8.1, 3.5, 1.9, "Removed before screening: 2,051\nDuplicates (PMID, DOI or\nnormalized title): 164\n"
        "Excluded by automated filter\n(no noise/hearing term in title,\nor no Indian setting): 1,887")
    box(0.2, 6.6, 5.6, 0.9, "Records screened on title and abstract: 502")
    box(6.3, 6.6, 3.5, 0.9, "Excluded on title and abstract: 448")
    box(0.2, 4.6, 5.6, 0.9, "Studies assessed for eligibility: 54\n(full text 47; abstract only 3; secondary source only 4)")
    box(6.3, 2.75, 3.5, 3.3, "Excluded: 20\nNo audiometry: 5\nNo usable prevalence or count\n(mean thresholds, latencies): 8\n"
        "Hospital or clinic sample: 2\nAcute acoustic trauma: 1\nStudy site outside India: 1\nDuplicate workforce: 2\n"
        "Full text without data: 1")
    box(0.2, 2.2, 5.6, 1.3, "Studies included: 34 (147 data rows)\nNoise dose-response: 18 studies (53 rows)\n"
        "Years of exposure: 8 studies (52 rows)\nPooled prevalence: 32 studies; exposed vs comparison: 11")
    arrow(3, 8.4, 3, 7.5); arrow(5.8, 9.05, 6.3, 9.05); arrow(3, 6.6, 3, 5.5); arrow(5.8, 7.05, 6.3, 7.05)
    arrow(3, 4.6, 3, 3.5); arrow(5.8, 5.05, 6.3, 5.05)
    fig.savefig(os.path.join(FIG, "Figure1_PRISMA.png"), bbox_inches="tight"); plt.close(fig)


def forest():
    rows = list(csv.DictReader(open(os.path.join(DA, "prevalence_set.csv"), encoding="utf-8")))
    pr = json.load(open(os.path.join(DA, "results", "prevalence.json"), encoding="utf-8"))["overall"]
    def wilson(y, n, z=1.96):
        p = y / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
        return 100 * p, 100 * (c - h), 100 * (c + h)
    sp = importlib.util.spec_from_file_location("m12", os.path.join(HERE, "12_prevalence_contrast.py"))
    m12 = importlib.util.module_from_spec(sp); sp.loader.exec_module(m12)
    order = ["textile/weaving", "mining/stone/quarry", "manufacturing/other", "agriculture", "transport/traffic/airport", "military"]
    rows.sort(key=lambda r: (order.index(m12.sector_group(r["sector"])), -int(r["cases"]) / int(r["n"])))
    ys, y, prev = [], 0, None
    for r in rows[::-1]:
        ys.append(y); y += 1
        g = m12.sector_group(r["sector"])
    ys = []; y = 0; heads = []
    for i, r in enumerate(rows):
        g = m12.sector_group(r["sector"])
        if g != prev:
            y += 1.3; heads.append((g, y)); prev = g
        y += 1; ys.append(y)
    top = y + 1
    fig, ax = plt.subplots(figsize=(6.5, 9.4), dpi=300)
    for g, yh in heads:
        ax.text(-60, top - yh, g[0].upper() + g[1:], ha="left", va="center", fontsize=7, style="italic", weight="bold")
    for r, yy in zip(rows, ys):
        p, lo, hi = wilson(int(r["cases"]), int(r["n"])); y = top - yy
        ax.plot([lo, hi], [y, y], color="black", lw=0.8); ax.plot(p, y, "s", color="black", ms=3)
        lab = f"{r['author'] or 'Study ' + r['study_no']} {r['year']}"
        ax.text(-3, y, lab, ha="right", va="center", fontsize=6.6)
        sec = r["sector"].split("(")[0].strip().rstrip(":")
        sec = sec[0].upper() + sec[1:28]
        ax.text(103, y, f"{sec}   {r['cases']}/{r['n']}", ha="left", va="center", fontsize=6.2)
    pp, plo, phi = pr["pooled_pct"]
    ax.fill([plo, pp, phi, pp], [0, 0.4, 0, -0.4], color="black")
    ax.text(-3, 0, f"Pooled (k = {pr['k']})", ha="right", va="center", fontsize=6.8, weight="bold")
    ax.text(103, 0, f"{pp:.1f}% ({plo:.1f} to {phi:.1f}); I² {pr['I2_pct'][0]:.0f}%", ha="left", va="center", fontsize=6.4)
    ax.set_xlim(0, 100); ax.set_ylim(-1, top); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("Hearing-loss prevalence among noise-exposed workers (%), 95% Wilson interval")
    fig.subplots_adjust(left=0.30, right=0.62)
    fig.savefig(os.path.join(FIG, "Figure4_prevalence_forest.png"), bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    prisma(); forest()
    if "--forest-only" in sys.argv: sys.exit()
    curve_fig("primary", "Workplace noise level, dB(A)", np.linspace(60, 108, 97), 85, "Figure2_noise_dose_response.png",
              "Hearing-loss prevalence by workplace noise level (18 studies, 53 groups)")
    curve_fig("years", "Years of noise exposure", np.linspace(0, 35, 71), 10, "Figure3_years_exposure.png",
              "Hearing-loss prevalence by years of exposure (8 studies, 52 groups)")
    print("figures written to", FIG)
