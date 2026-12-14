"""Check that the deposited extraction, protocol and inclusion rules agree with each other.

1. Rebuilding the master sheet from the three batch sheets with src/02_merge_extraction.py gives exactly the
   committed data_extraction/extraction_master_v1.csv.
2. The study and row counts stated in PROTOCOL_v1.md match the master sheet.
3. Only one prevalence/count arithmetic mismatch exists (study 08, an error in the source paper).
4. The second-reviewer random sample in the protocol is reproduced by its stated seed.
5. No source full texts are present in the repository.
6. Applying the logged corrections (src/05_apply_review_corrections.py) to v1 gives exactly the committed
   extraction_master_v2.csv, with the stated counts (34 included / 20 excluded studies, 147 included rows).
7. Rebuilding the analysis sets from v2 (src/10_build_analysis_sets.py) gives exactly the committed data_analysis/.

Needs only the Python standard library.  `python verify.py --selftest` corrupts one value in a temporary copy
and confirms that check 1 catches it.
"""
import csv
import glob
import os
import random
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
MASTER = os.path.join(ROOT, "data_extraction", "extraction_master_v1.csv")
MASTER_V2 = os.path.join(ROOT, "data_extraction", "extraction_master_v2.csv")
PROTOCOL = os.path.join(ROOT, "PROTOCOL_v1.md")
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'  | ' + detail if detail else ''}")


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def rebuild(tmpdir):
    out = os.path.join(tmpdir, "master_rebuilt.csv")
    env = dict(os.environ, NIHL_MASTER_OUT=out)
    p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "src", "02_merge_extraction.py")],
                       env=env, capture_output=True, text=True)
    if p.returncode != 0:
        print(p.stdout, p.stderr)
    return out


def main(master_path=MASTER):
    with tempfile.TemporaryDirectory() as td:
        rebuilt = rows(rebuild(td))
    committed = rows(master_path)
    check("1 master sheet rebuilds identically from the batch sheets", rebuilt == committed,
          f"{len(committed)} rows")

    inc = [r for r in committed if r["include"] == "yes"]
    exc_studies = {r["study_no"] for r in committed if r["include"] == "no"}
    inc_studies = {r["study_no"] for r in inc}
    dose = [r for r in inc if (r["noise_mean_dBA"] or r["noise_low_dBA"]) and r["prev_hl_pct"] and r["n"]]
    yrs = [r for r in inc if "exposure_years_stratum" in r["flags"] and r["prev_hl_pct"] and r["n"]]
    got = (len(inc_studies), len(exc_studies), len(inc), len(dose), len({r["study_no"] for r in dose}),
           len(yrs), len({r["study_no"] for r in yrs}))
    check("2a counts: studies in/out, rows, dose rows/studies, years rows/studies",
          got == (35, 19, 132, 68, 25, 37, 9), str(got))
    proto = open(PROTOCOL, encoding="utf-8").read()
    check("2b protocol states the same counts",
          "35 included studies (132 data rows)" in proto and "19 excluded studies" in proto)

    bad = []
    for r in inc:
        if r["n"] and r["n_hl"] and r["prev_hl_pct"]:
            if abs(100 * float(r["n_hl"]) / float(r["n"]) - float(r["prev_hl_pct"])) > 1.0:
                bad.append(r["study_no"])
    check("3 only the known source-paper arithmetic error (study 08)", bad == ["08"], str(bad))

    primary = sorted({r["study_no"] for r in inc if r["source_type"] != "secondary_review"})
    rng = random.Random(20261213)
    a = sorted(rng.sample(primary, 8))
    b = sorted(rng.sample(sorted(exc_studies), 4))
    want_a = ["19", "23", "27", "28", "33", "36", "43", "P43073918"]
    want_b = ["01", "07", "37", "P36408437"]
    check("4 second-reviewer sample reproduces from seed 20261213", (a, b) == (want_a, want_b), f"{a} {b}")

    stray = [f for f in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True)
             if f.lower().endswith((".pdf", ".xml")) or os.sep + "fulltexts" + os.sep in f]
    check("5 no source full texts in the repository", not stray, str(stray[:3]))

    with tempfile.TemporaryDirectory() as td:
        v2 = os.path.join(td, "v2.csv")
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "src", "05_apply_review_corrections.py")],
                       env=dict(os.environ, NIHL_MASTER_V2_OUT=v2), capture_output=True, text=True)
        same = os.path.exists(v2) and rows(v2) == rows(MASTER_V2)
        r2 = rows(MASTER_V2)
        inc2 = [r for r in r2 if r["include"] == "yes"]
        got2 = (len({r["study_no"] for r in inc2}), len({r["study_no"] for r in r2}) - len({r["study_no"] for r in inc2}),
                len(inc2))
        check("6 v2 = v1 + logged corrections; 34 in / 20 out / 147 rows", same and got2 == (34, 20, 147), str(got2))
        sets = os.path.join(td, "sets")
        subprocess.run([sys.executable, "-I", os.path.join(ROOT, "src", "10_build_analysis_sets.py")],
                       env=dict(os.environ, NIHL_MASTER_V2=MASTER_V2, NIHL_SETS_OUT=sets), capture_output=True, text=True)
        names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(ROOT, "data_analysis", "*.csv"))
                       if not os.path.basename(f).startswith("rob_"))
        diff = [n for n in names if not os.path.exists(os.path.join(sets, n))
                or rows(os.path.join(sets, n)) != rows(os.path.join(ROOT, "data_analysis", n))]
        check("7 analysis sets rebuild identically from v2", bool(names) and not diff, f"{len(names)} files; differ {diff}")

    rob_checks()
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


def load_src(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""), os.path.join(ROOT, "src", name))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rob_checks():
    """Risk of bias: the final appraisal follows from Reviewer 1 + the settled disagreements, and SA10 used it."""
    import json
    da = os.path.join(ROOT, "data_analysis")
    m16, m17 = load_src("16_rob_reviewer1_and_compare.py"), load_src("17_settle_rob.py")
    r1 = {r["study_no"]: r for r in rows(os.path.join(da, "rob_reviewer1.csv"))}
    res = rows(os.path.join(da, "rob_resolutions.csv"))
    want = {(r["study_no"], r["item"]): m17.OVERRIDES.get((r["study_no"], r["item"]), (r["reviewer1"],))[0] for r in res}
    got = {(r["study_no"], r["item"]): r["settled"] for r in res}
    check("8 every disagreement is settled by the rule in src/17 (Reviewer 1 unless a logged override)",
          want == got and all(got[k] != "" for k in got), f"{len(res)} disagreements")
    final = rows(os.path.join(da, "rob_final.csv"))
    bad = []
    for f in final:
        for k in m16.ITEMS:
            if f[k] != got.get((f["study_no"], k), r1[f["study_no"]][k]):
                bad.append((f["study_no"], k))
        if f["high_risk_sa10"] != m16.high_risk(f):
            bad.append((f["study_no"], "SA10"))
    high = {f["study_no"] for f in final if f["high_risk_sa10"] == "HIGH"}
    check("9 rob_final = Reviewer 1 + settled answers; SA10 rule applied; 30 studies, 16 high risk",
          not bad and len(final) == 30 and len(high) == 16, f"{bad[:5]} high={len(high)}")
    dose = {r["study_no"] for r in rows(os.path.join(da, "dose_set.csv"))}
    n = json.load(open(os.path.join(da, "results", "real_primary_sa10.json"), encoding="utf-8"))["n_studies"]
    check("10 SA10 fit used the dose set minus the final high-risk studies", n == len(dose - high), f"{n} vs {len(dose - high)}")
    m18 = load_src("18_lfk_index.py")
    lk = json.load(open(os.path.join(da, "results", "lfk_prevalence.json"), encoding="utf-8"))
    v, _ = m18.lfk(*m18.effects(rows(os.path.join(da, "prevalence_set.csv"))))
    check("11 LFK index reproduces from the prevalence set", round(v, 3) == lk["all"]["lfk"], f"{v:.3f} vs {lk['all']['lfk']}")


def selftest():
    data = rows(MASTER)
    i = next(k for k, r in enumerate(data) if r["include"] == "yes" and r["n"])
    data[i]["n"] = str(int(float(data[i]["n"])) + 1)
    with tempfile.TemporaryDirectory() as td:
        bad = os.path.join(td, "tampered.csv")
        with open(bad, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0].keys()))
            w.writeheader()
            w.writerows(data)
        print("selftest: running checks on a copy with one n changed (check 1 must FAIL)\n")
        rc = main(bad)
    caught = rc == 1 and results[0] is False
    print(f"\nselftest {'PASSED: tampering was caught' if caught else 'FAILED: tampering not caught'}")
    return 0 if caught else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
