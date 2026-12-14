"""Compare the second reviewer's worksheet with the master extraction (protocol section 10).

Unit of comparison = each master data row of the 8 re-extracted studies. A field agrees when the reviewer's
matched row has the same value (numbers equal after rounding to 1 decimal; prevalence within 0.1 points).
A master row with no matching reviewer row counts as disagreement on every field the master filled.
Rows are matched by an explicit map (group labels are worded differently by the two extractors).

Protocol decision rule: if exact agreement on n or on cases is below 90% of fields, double extraction is
extended to all included studies.

Output: data_extraction/second_review_comparison.csv and docs/SECOND_REVIEW_AGREEMENT.md
"""
import csv
import os
import sys

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
WB = os.path.join(ROOT, "second_reviewer_packet", "NIHL_second_reviewer_worksheet_completed.xlsx")
MASTER = os.path.join(ROOT, "data_extraction", "extraction_master_v1.csv")

# master (study_no, group_label prefix) -> reviewer (study_no, group label prefix); None = reviewer has no row
MATCH = {
    ("19", "Work experience 1-5"): ("19", "Work experience 1–5"),
    ("19", "Work experience 6-10"): ("19", "Work experience 6–10"),
    ("19", "Work experience 11-15"): ("19", "Work experience 11–15"),
    ("19", "Work experience 16-20"): ("19", "Work experience 16–20"),
    ("19", "Work experience 21-30"): ("19", "Work experience 21–30"),
    ("23", "All noise-exposed"): ("23", "All plywood"),
    ("27", "Test group"): ("27", "Noise-exposed"),
    ("27", "Control"): None,
    ("28", "Textile workers"): ("28", "Textile workers"),
    ("28", "Controls"): None,
    ("33", "Tractor-driving"): ("33", "Tractor-driving"),
    ("33", "Non-tractor"): ("33", "Non-tractor"),
    ("36", "Tractor drivers"): ("36", "Tractor drivers"),
    ("36", "Control group"): ("36", "Control group"),
    ("43", "Saw mill"): ("43", "Saw-mill"),
    ("43", "Printing press"): ("43", "Printing-press"),
    ("P43073918", "Noise-exposed mine"): ("P43073918", "All noise-exposed"),
}
# master column -> reviewer column index (0-based, Re-extraction sheet)
FIELDS = {"n": 4, "n_hl": 5, "noise_mean_dBA": 8, "noise_low_dBA": 9, "noise_high_dBA": 10,
          "exposure_years_mean": 12, "exposure_years_low": 13, "exposure_years_high": 14, "age_mean": 15}


def num(v):
    try:
        return round(float(v), 1)
    except (TypeError, ValueError):
        return None


def main():
    wb = load_workbook(WB, data_only=True)
    rev = [r for r in wb["Re-extraction"].iter_rows(min_row=3, values_only=True) if r[0] and any(r[2:])]
    master = [r for r in csv.DictReader(open(MASTER, encoding="utf-8"))]
    out, tally = [], {}
    for (sno, mlab), target in MATCH.items():
        m = next(r for r in master if r["study_no"] == sno and r["group_label"].startswith(mlab))
        rr = None
        if target:
            rr = [r for r in rev if str(r[0]) == target[0] and str(r[2]).startswith(target[1])]
            assert len(rr) == 1, (sno, mlab, len(rr))
            rr = rr[0]
        for f, j in FIELDS.items():
            mv, rv = num(m[f]), (num(rr[j]) if rr else None)
            if mv is None and rv is None:
                continue
            agree = mv == rv
            tally.setdefault(f, [0, 0])
            tally[f][0] += agree
            tally[f][1] += 1
            out.append(dict(study_no=sno, master_group=m["group_label"], reviewer_group=(rr[2] if rr else "(no row)"),
                            field=f, master=m[f], reviewer=("" if not rr or rr[j] is None else rr[j]),
                            agree="yes" if agree else "NO"))
    path = os.path.join(ROOT, "data_extraction", "second_review_comparison.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    scr = {r[0]: r[2] for r in wb["Re-screening"].iter_rows(min_row=2, max_row=5, values_only=True)}
    mdec = {s: ("Include" if any(r["include"] == "yes" for r in master if r["study_no"] == s) else "Exclude") for s in scr}
    po = sum(scr[s] == mdec[s] for s in scr) / len(scr)
    pm = sum(v == "Exclude" for v in mdec.values()) / len(scr)
    pr = sum(v == "Exclude" for v in scr.values()) / len(scr)
    pe = pm * pr + (1 - pm) * (1 - pr)
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")

    print("field agreement (agree / fields compared):")
    for f, (a, t) in tally.items():
        print(f"  {f:22s} {a:2d}/{t:2d}  {100 * a / t:5.1f}%")
    nc = tally["n"][0] / tally["n"][1], tally["n_hl"][0] / tally["n_hl"][1]
    print(f"screening: {sum(scr[s] == mdec[s] for s in scr)}/{len(scr)} agree; kappa = {kappa:.2f}")
    print("decision rule (n or cases < 90%):", "TRIGGERED -> extend double extraction to all studies"
          if min(nc) < 0.90 else "not triggered")
    for s in scr:
        print(f"  screen {s}: master {mdec[s]}, reviewer {scr[s]}")
    return tally, (po, kappa, scr, mdec)


if __name__ == "__main__":
    main()
