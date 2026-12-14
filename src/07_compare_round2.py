"""Round 2 of the second-reviewer check: compare the reviewer's double extraction of the remaining 23 studies
with master v2 (protocol section 10).

Matching: each master row is paired with the reviewer row of the same study whose group label shares the most
words (after normalising synonyms), using exposure-year bounds and n only to break ties. n is NOT used as the main
key, so agreement on n is not built in. A master row with no reasonable partner (score < 1) counts as disagreement on
every field the master filled. Reviewer rows with no master partner (totals, extra splits) are listed, not scored.

Output: data_extraction/second_review_round2_comparison.csv, data_extraction/second_review_round2_unmatched.csv
"""
import csv
import os
import re
import sys

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WB = os.path.join(ROOT, "second_reviewer_packet_round2", "NIHL_round2_double_extraction_completed.xlsx")
MASTER = os.path.join(ROOT, "data_extraction", "extraction_master_v2.csv")
FIELDS = {"n": 4, "n_hl": 5, "noise_mean_dBA": 8, "noise_low_dBA": 9, "noise_high_dBA": 10,
          "exposure_years_mean": 12, "exposure_years_low": 13, "exposure_years_high": 14, "age_mean": 15}
SYN = {"service": "experience", "exposure": "experience", "years": "experience", "work": "experience",
       "room": "", "staff": "", "workers": "", "worker": "", "trades": "", "trade": "", "group": "",
       "jewelry": "jewellery", "get": "graduate", "srm": "senior", "controls": "control", "unexposed": "control",
       "reference": "control", "non": "non", "ginning": "exposed", "exposed": "exposed"}

# Pairings checked by hand where word overlap picks the wrong partner. (study, master label prefix) -> reviewer label
# prefix, or None = the reviewer entered no row for this group (a different split of the same workers, or omitted).
OVERRIDE = {
    ("09", "Area: Industrial area A"): "Work zone A",
    ("10", "Iron mill"): "Iron mill",
    ("14", "Trade: Others"): None,
    ("25", "Plastic weavers"): "Textile workers",
    ("P42891279", "Administrative office"): "Administration",
    ("40", "Operator | exposure"): None,   # reviewer split ALL workers by experience; master split operators only
}


def toks(s):
    out = set()
    for w in re.findall(r"[a-z]+|\d+", s.lower().replace("–", "-")):
        w = SYN.get(w, w)
        if w and w not in {"y", "and", "the", "of", "all", "in", "a", "db", "dba"}:
            out.add(w)
    return out


def num(v):
    try:
        return round(float(v), 1)
    except (TypeError, ValueError):
        return None


def main():
    ws = load_workbook(WB, data_only=True)["Re-extraction"]
    rev = [r for r in ws.iter_rows(min_row=3, values_only=True)
           if r[0] and str(r[0]) != "EXAMPLE" and any(v not in (None, "") for v in r[2:7])]
    master = [r for r in csv.DictReader(open(MASTER, encoding="utf-8")) if r["include"] == "yes" and r["batch"] != "R2"]  # rows added after this review are not compared
    studies = {str(r[0]).lstrip("0") for r in rev}
    rows, used, tally = [], set(), {}
    for m in master:
        s = m["study_no"].lstrip("0")
        if s not in studies:
            continue
        best, bscore = None, 0.0
        ov = next((v for (os_, lab), v in OVERRIDE.items() if os_ == m["study_no"] and m["group_label"].startswith(lab)), "")
        if ov != "":
            hit = [i for i, r in enumerate(rev) if ov is not None and str(r[0]).lstrip("0") == s and str(r[2]).startswith(ov)]
            best, bscore = (hit[0], 99) if hit else (None, 0)
        for i, r in enumerate(rev if ov == "" else []):
            if str(r[0]).lstrip("0") != s:
                continue
            sc = len(toks(m["group_label"]) & toks(str(r[2])))
            sc += 0.5 * (num(m["exposure_years_low"]) is not None and num(m["exposure_years_low"]) == num(r[13]))
            sc += 0.5 * (num(m["exposure_years_high"]) is not None and num(m["exposure_years_high"]) == num(r[14]))
            sc += 0.4 * (num(m["n"]) == num(r[4]))
            if sc > bscore:
                best, bscore = i, sc
        r = rev[best] if best is not None and bscore >= 1 else None
        if r is not None:
            used.add(best)
        for f, j in FIELDS.items():
            mv, rv = num(m[f]), (num(r[j]) if r is not None else None)
            if mv is None and rv is None:
                continue
            ok = mv == rv
            tally.setdefault(f, [0, 0])
            tally[f][0] += ok
            tally[f][1] += 1
            rows.append(dict(study_no=m["study_no"], master_group=m["group_label"],
                             reviewer_group=str(r[2]) if r is not None else "(no matching row)",
                             field=f, master=m[f], reviewer="" if r is None or r[j] is None else r[j],
                             agree="yes" if ok else "NO", reviewer_comment="" if r is None else (r[19] or "")))
    with open(os.path.join(ROOT, "data_extraction", "second_review_round2_comparison.csv"), "w",
              encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    extra = [dict(study_no=r[0], group=r[2], n=r[4], cases=r[5], comment=r[19] or "")
             for i, r in enumerate(rev) if i not in used]
    with open(os.path.join(ROOT, "data_extraction", "second_review_round2_unmatched.csv"), "w",
              encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(extra[0]))
        w.writeheader()
        w.writerows(extra)
    print("field agreement (agree / compared):")
    for f, (a, t) in tally.items():
        print(f"  {f:22s} {a:3d}/{t:3d}  {100 * a / t:5.1f}%")
    print("reviewer rows without a master partner:", len(extra))
    return tally


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
