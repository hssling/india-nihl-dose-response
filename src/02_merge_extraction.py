"""Merge the three verified extraction sheets into one master file with inclusion decisions and flags.

Inputs (data_extraction/):
  extraction_pmc_v1_2026-12-13.csv   12 PubMed Central studies, keyed by PMID (verified against PMC XML)
  extraction_batchA_2026-12-13.csv   studies #1-#18 from fulltexts/
  extraction_batchB_2026-12-13.csv   studies #19-#43 from fulltexts/ (+ abstract-only #4, #36, #43)
Output: data_extraction/extraction_master_v1.csv

Every inclusion decision made here is a rule written in code, so the PRISMA exclusion counts can be
regenerated from this script.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data_extraction")

# PMC rows superseded by full-text extraction in batch A (same paper, better source)
PMID_TO_STUDY = {"23613650": "9", "39559094": "10", "39559140": "11"}

# Study-level exclusions decided after extraction (reason recorded in the master file)
EXCLUDE = {
    "16": "hospital outpatient sample (clinic-attendee rule)",
    "P36408437": "pilot of the same tea-factory workforce as P42891279 (larger, later study kept)",
    "P28432372": "no hearing-loss prevalence (BERA latencies only)",
    "P29743779": "no hearing-loss count (approximate proportions only)",
    "39": "duplicate publication: same Sukinda chromite-mine workforce (n=500) as study 09, Kerketta 2012 (09 kept)",
}

# First authors missing from the saved text copies, taken from the citing review (Basu 2022 refs 15, 28, 34)
AUTHOR_FIX = {"08": "Oliveira", "22": "Aboobackr", "25": "Solanki"}

# Secondary-source rows: studies with no reachable full text or abstract; counts from Basu et al. 2022,
# Indian J Community Med, Table 2 (PMC9400345). Prevalence pool only; no noise data. Sensitivity: drop.
SECONDARY = [
    dict(study_no="29", first_author="Biswas", year="2018", state_city="Raipur, Chhattisgarh (title)",
         sector="Industrial", n="167", n_hl="83"),
    dict(study_no="30", first_author="Gupta", year="2015", state_city="", sector="Traffic police",
         n="150", n_hl="33"),
    dict(study_no="31", first_author="Jain", year="2017", state_city="", sector="Marble factory",
         n="30", n_hl="14"),
    dict(study_no="32", first_author="Rao", year="2015", state_city="", sector="Sugarcane industry",
         n="60", n_hl="11"),
]


def read(name):
    return list(csv.DictReader(open(os.path.join(D, name), encoding="utf-8")))


def main():
    rows = []
    for r in read("extraction_pmc_v1_2026-12-13.csv"):
        if r["pmid"] in PMID_TO_STUDY:
            continue
        r["study_no"] = "P" + r["pmid"]
        r["source_type"] = "full_text" if "abstract only" not in r["notes"].lower() else "abstract_only"
        r["batch"] = "pmc_v1"
        rows.append(r)
    for name, b in [("extraction_batchA_2026-12-13.csv", "A"), ("extraction_batchB_2026-12-13.csv", "B")]:
        for r in read(name):
            r["batch"] = b
            rows.append(r)
    for s in SECONDARY:
        r = {k: "" for k in rows[0]}
        r.update(s, group_label="All workers (NIHL count)", is_control="0", noise_metric="not_measured",
                 prev_hl_pct=f"{100 * int(s['n_hl']) / int(s['n']):.1f}", source_type="secondary_review",
                 evidence="Basu et al. 2022 IJCM Table 2 (NIHL column)", notes="secondary source; computed", batch="basu2022")
        rows.append(r)

    problems = 0
    for r in rows:
        if r["study_no"] in AUTHOR_FIX and (not r["first_author"].strip() or r["first_author"].startswith("NR")):
            r["first_author"] = AUTHOR_FIX[r["study_no"]]
        key = r["study_no"]
        excluded = r["group_label"].strip().upper() == "EXCLUDED"
        r["include"] = "no" if excluded or key in EXCLUDE else "yes"
        r["exclusion_reason"] = EXCLUDE.get(key, r["notes"][:160] if excluded else "")
        notes = r["notes"].lower()
        flags = []
        if "overlap" in notes:
            flags.append("overlaps_other_rows")
        if r["source_type"] in ("abstract_only", "secondary_review", "ocr_scan"):
            flags.append(r["source_type"])
        if "unreliable" in notes or "low reliability" in notes:
            flags.append("low_reliability")
        if "exposure" in r["group_label"].lower() or "experience" in r["group_label"].lower() or "service" in r["group_label"].lower():
            flags.append("exposure_years_stratum")
        r["flags"] = ";".join(flags)
        # arithmetic check: a stated or computed prevalence must match n_hl / n
        if r["include"] == "yes" and r["n"] and r["n_hl"] and r["prev_hl_pct"]:
            calc = 100 * float(r["n_hl"]) / float(r["n"])
            if abs(calc - float(r["prev_hl_pct"])) > 1.0:
                problems += 1
                print(f"ARITHMETIC {key} | {r['group_label'][:40]} | n_hl/n = {calc:.1f}% vs stated {r['prev_hl_pct']}%")

    cols = ["study_no", "batch", "include", "exclusion_reason", "flags"] + [c for c in rows[0].keys()
            if c not in ("study_no", "batch", "include", "exclusion_reason", "flags", "pmid")]
    # NIHL_MASTER_OUT lets verify.py rebuild the master into a temp file and compare
    out = os.environ.get("NIHL_MASTER_OUT", os.path.join(D, "extraction_master_v1.csv"))
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    inc = [r for r in rows if r["include"] == "yes"]
    studies_inc = sorted({r["study_no"] for r in inc}, key=str)
    studies_exc = sorted({r["study_no"] for r in rows} - set(studies_inc), key=str)
    dose = [r for r in inc if (r["noise_mean_dBA"] or r["noise_low_dBA"]) and r["prev_hl_pct"] and r["n"]]
    yrs = [r for r in inc if "exposure_years_stratum" in r["flags"] and r["prev_hl_pct"] and r["n"]]
    print(f"\nstudies included: {len(studies_inc)} | excluded: {len(studies_exc)} | data rows included: {len(inc)}")
    print(f"rows usable for noise dose-response (noise level + n + prevalence): {len(dose)} "
          f"from {len({r['study_no'] for r in dose})} studies")
    print(f"exposure-years strata rows (n + prevalence): {len(yrs)} from {len({r['study_no'] for r in yrs})} studies")
    print(f"arithmetic mismatches: {problems}")
    print(f"written: {out}")


if __name__ == "__main__":
    main()
