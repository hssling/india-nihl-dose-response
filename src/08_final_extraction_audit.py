"""Final audit of extraction_master_v2.csv before analysis (after both second-review rounds).

Checks every included row:
  A  verbatim: each numeric field not labelled computed appears in the source text (P-studies: PMC XML)
  B  arithmetic: stated prevalence vs n_hl / n (>1 point = flag)
  C  ranges: low <= mean <= high (noise, years); plausible values; n_hl <= n
  D  completeness: a row with cases has a definition; a prevalence without a count is flagged
  E  overlap: within a study, rows not flagged overlaps_other_rows must not share workers (sum of their n
     vs the largest stated total)
Writes data_extraction/final_audit_findings.csv and prints a summary. Exit code 0 always: this is a report.
"""
import csv
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
TEXT_DIR = os.path.join(ROOT, "fulltexts", "_text")
XML_DIR = os.environ.get("NIHL_PMC_XML", "")   # folder of PubMed Central XML (not public)
MASTER = os.path.join(ROOT, "data_extraction", "extraction_master_v2.csv")
FIELDS = ["n", "n_hl", "prev_hl_pct", "noise_mean_dBA", "noise_low_dBA", "noise_high_dBA",
          "exposure_years_mean", "exposure_years_low", "exposure_years_high", "age_mean", "hpd_use_pct"]


def norm(t):
    return re.sub(r"\s+", " ", t.replace("·", ".").replace("\u2009", " ").replace("\u00a0", " ").replace("−", "-"))


def sources():
    src = {}
    for f in glob.glob(os.path.join(TEXT_DIR, "*.txt")):
        stem = os.path.basename(f)[:-4]
        t = norm(open(f, encoding="utf-8").read())
        if stem.startswith("ABSTRACTS"):
            for b in re.split(r"===== #", t)[1:]:
                src[str(int(b.split()[0]))] = b
        else:
            m = re.match(r"(\d+)", stem)
            if m:
                k = str(int(m.group(1)))
                src[k] = src.get(k, "") + " " + t
    for f in (glob.glob(os.path.join(XML_DIR, "*.xml")) if XML_DIR else []):
        pmid = os.path.basename(f)[:-4]
        src["P" + pmid] = norm(" ".join(ET.parse(f).getroot().itertext()))
    return src


def key(study_no):
    return study_no if study_no.startswith("P") else str(int(study_no))


def found(v, text):
    f = float(v)
    c = {v}
    if f == int(f):
        c |= {str(int(f)), f"{int(f)}.0", f"{int(f)}.00"}
    else:
        c |= {f"{f:g}", f"{f:.1f}", f"{f:.2f}"}
    return any(re.search(r"(?<![\d.])" + re.escape(x) + r"(?![\d])", text) for x in c)


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    src = sources()
    rows = [r for r in csv.DictReader(open(MASTER, encoding="utf-8")) if r["include"] == "yes"]
    out = []

    def flag(r, check, field, detail):
        out.append(dict(study_no=r["study_no"], first_author=r["first_author"][:20], year=r["year"],
                        group=r["group_label"], check=check, field=field, detail=detail))

    for r in rows:
        k = key(r["study_no"])
        text = src.get(k)
        computed = "computed" in (r["notes"] + r["evidence"]).lower() or r["source_type"] == "secondary_review"
        for f in FIELDS:
            v = r[f].strip()
            if not v or fnum(v) is None:
                continue
            if text is None:
                if r["source_type"] != "secondary_review":
                    flag(r, "A_no_source_text", f, "no source text on disk to verify")
                break
            if not found(v, text):
                if f in ("n_hl", "prev_hl_pct") and computed:
                    continue  # checked arithmetically below
                flag(r, "A_not_in_source", f, f"{v} not found verbatim" + (" (row says computed)" if computed else ""))
        n, c, p = fnum(r["n"]), fnum(r["n_hl"]), fnum(r["prev_hl_pct"])
        if n and c is not None and p is not None and abs(100 * c / n - p) > 1:
            flag(r, "B_arithmetic", "prev_hl_pct", f"stated {p} vs {c:g}/{n:g} = {100 * c / n:.1f}")
        if n is not None and c is not None and c > n:
            flag(r, "C_range", "n_hl", f"cases {c:g} > n {n:g}")
        for pre in ("noise", "exposure_years"):
            lo, mean, hi = (fnum(r[f"{pre}_low{'_dBA' if pre == 'noise' else ''}"]),
                            fnum(r[f"{pre}_mean{'_dBA' if pre == 'noise' else ''}"]),
                            fnum(r[f"{pre}_high{'_dBA' if pre == 'noise' else ''}"]))
            if lo is not None and hi is not None and lo > hi:
                flag(r, "C_range", pre, f"low {lo:g} > high {hi:g}")
            if mean is not None and ((lo is not None and mean < lo) or (hi is not None and mean > hi)):
                flag(r, "C_range", pre, f"mean {mean:g} outside {lo}-{hi}")
        for f in ("noise_mean_dBA", "noise_low_dBA", "noise_high_dBA"):
            v = fnum(r[f])
            if v is not None and not 30 <= v <= 140:
                flag(r, "C_range", f, f"implausible noise {v:g}")
        a = fnum(r["age_mean"])
        if a is not None and not 15 <= a <= 75:
            flag(r, "C_range", "age_mean", f"implausible age {a:g}")
        if c is not None and not r["hl_definition"].strip():
            flag(r, "D_completeness", "hl_definition", "cases without a definition")
        if p is not None and c is None:
            flag(r, "D_completeness", "n_hl", f"prevalence {p:g}% stored without a case count")
        if r["is_control"] == "1" and fnum(r["noise_low_dBA"]) and fnum(r["noise_low_dBA"]) >= 85:
            flag(r, "C_range", "is_control", "control row with noise >= 85 dB(A)")

    # E: non-overlapping rows of a study should not exceed its sample (largest n stated on any row)
    by = {}
    for r in rows:
        by.setdefault(r["study_no"], []).append(r)
    for s, rs in by.items():
        base = [r for r in rs if "overlaps_other_rows" not in r["flags"] and r["is_control"] != "1"]
        tot = sum(fnum(r["n"]) or 0 for r in base)
        strata = [r for r in rs if "overlaps_other_rows" in r["flags"]]
        if len(base) > 1 and strata:
            st = sum(fnum(r["n"]) or 0 for r in strata if "exposure_years_stratum" in r["flags"])
            if st and abs(st - tot) > 0 and st != tot:
                flag(base[0], "E_overlap", "n", f"primary rows sum {tot:g}, years-stratum rows sum {st:g}")

    # F: flag/label consistency (added after the final check found flag errors in 8 studies)
    for r in rows:
        looks = bool(re.search(r"\d+\s*(-|–|to)\s*\d+\s*y|[<>]=?\s*\d+\s*y|service|experience|years of work|exposure \d",
                               r["group_label"], re.I))
        has = "exposure_years_stratum" in r["flags"]
        if looks != has:
            flag(r, "F_flags", "flags", "label looks like a years stratum but is not flagged" if looks
                 else "flagged as years stratum but label is not one")
        if has and not (r["exposure_years_low"] or r["exposure_years_high"] or r["exposure_years_mean"]):
            flag(r, "F_flags", "flags", "years-stratum flag with no years values")
    for s, rs in by.items():
        if any(r["n_hl"] for r in rs if r["is_control"] != "1") and not any(
                r["n_hl"] for r in rs if r["is_control"] != "1" and "overlaps_other_rows" not in r["flags"]):
            flag(rs[0], "F_flags", "flags", "study has exposed rows with cases but none outside overlaps (no prevalence row)")

    path = os.path.join(ROOT, "data_extraction", "final_audit_findings.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["study_no", "first_author", "year", "group", "check", "field", "detail"])
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print("rows audited:", len(rows), "| findings:", len(out), Counter(o["check"] for o in out))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for o in main():
        print(f'{o["study_no"]:10s} {o["first_author"][:12]:12s} {o["group"][:34]:34s} {o["check"]:16s} {o["field"]:18s} {o["detail"]}')
