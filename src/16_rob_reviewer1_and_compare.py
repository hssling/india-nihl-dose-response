"""Risk of bias: assemble Reviewer 1's appraisal, verify its quotes, compare with Reviewer 2, apply the SA10 rule.

  python -I src/16_rob_reviewer1_and_compare.py assemble <json> [<json> ...]
      Reviewer 1 (Siddalingaiah H S) appraisal from JSON files -> data_analysis/rob_reviewer1.csv. Every non-empty quote
      must appear in the study's source text (whitespace- and case-insensitive); failures are listed and the
      script exits 1. Source texts: folder in env NIHL_ROB_TEXT (one file per study, S<no>[...].txt).
  python -I src/16_rob_reviewer1_and_compare.py compare <reviewer2.xlsx>
      Item-by-item agreement and Cohen's kappa; disagreements -> data_analysis/rob_disagreements.csv.
  python -I src/16_rob_reviewer1_and_compare.py finalise
      data_analysis/rob_final.csv = Reviewer 1 answers with the settled answers from rob_resolutions.csv applied;
      adds high_risk_sa10 by the rule in docs/ROB_APPRAISAL_GUIDE.md.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data_analysis")
ITEMS = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "N1", "N2a", "N2b", "N2c", "N3"]
ALLOWED = {**{q: {"Yes", "No", "Unclear", "Not applicable"} for q in ITEMS[:9]},
           "N1": {"Dosimetry or 8-h LAeq", "Sound level meter spot readings", "Not measured or not reported"},
           **{q: {"Yes", "No", "Unclear"} for q in ITEMS[10:]}}


# Reviewer 1's own review of the draft answers (each checked against the source text, 14 December 2026)
REVIEW_EDITS = {
    ("22", "N1"): ("Not measured or not reported",
                   "A personal dosimeter is named but no measured level is reported; exposure is given only as the "
                   "inclusion criterion '>85 dB' (consistent with extraction item A2)."),
    ("38", "Q8"): ("Unclear", "Table 3 gives percentages with group n but no case counts; scored as for studies 36 "
                              "and 43 (percentages with n only)."),
}


def norm(t):
    return re.sub(r"[^a-z0-9]+", "", t.lower())


def study_no(fname):
    m = re.match(r"S(P?\d+)", os.path.basename(fname))
    s = m.group(1)
    return s if s.startswith("P") or s == "4" else s.zfill(2)


def high_risk(r):
    if r["N1"] == "Not measured or not reported":
        return "HIGH"
    return "HIGH" if not any(r[k] == "Yes" for k in ("N2a", "N2b", "N2c")) else "not high"


def assemble(paths):
    tdir = os.environ.get("NIHL_ROB_TEXT", "")
    texts = {study_no(f): norm(open(os.path.join(tdir, f), encoding="utf-8", errors="ignore").read())
             for f in os.listdir(tdir)} if tdir else {}
    rows, bad = [], []
    for p in paths:
        for st in json.load(open(p, encoding="utf-8")):
            no = study_no(st["file"])
            r = dict(study_no=no, author_year=st.get("first_author_year", ""), reviewer="Siddalingaiah H S")
            for k in ITEMS:
                it = st["items"][k]
                a = it["answer"].strip()
                if a not in ALLOWED[k]:
                    bad.append(f"{no} {k}: answer '{a}' not allowed")
                q = it.get("quote", "").strip()
                if q and texts and norm(q) not in texts.get(no, ""):
                    bad.append(f"{no} {k}: quote not found in source: {q[:80]}")
                if not q and a not in ("Unclear",) and not (k == "N1" and a == "Not measured or not reported"):
                    bad.append(f"{no} {k}: answer '{a}' given without a supporting quote")
                note = it.get("note", "")
                if (no, k) in REVIEW_EDITS:
                    a, why = REVIEW_EDITS[(no, k)]
                    note = f"[Reviewer 1 review: changed from '{it['answer']}'] {why}"
                r[k], r[k + "_quote"], r[k + "_note"] = a, q, note
            r["high_risk_sa10"] = high_risk(r)
            rows.append(r)
    rows.sort(key=lambda r: (r["study_no"].startswith("P"), r["study_no"].lstrip("P").zfill(9)))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "rob_reviewer1.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} studies written; {len(bad)} problems")
    for b in bad:
        print("  ", b)
    return 1 if bad else 0


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def compare(xlsx):
    from openpyxl import load_workbook
    ws = load_workbook(xlsx, data_only=True)["Appraisal"]
    r2 = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        no = str(row[0]).strip().strip("'\"")       # Excel may drop leading zeros or add quote marks
        no = no if no.startswith("P") or no == "4" else no.zfill(2)
        r2[no] = {k: (row[2 + i] or "").strip() for i, k in enumerate(ITEMS)}
        r2[no]["comment"] = row[2 + len(ITEMS) + 1] or ""
    r1 = {r["study_no"]: r for r in csv.DictReader(open(os.path.join(OUT, "rob_reviewer1.csv"), encoding="utf-8"))}
    common = sorted(set(r1) & set(r2))
    assert set(r1) == set(r2), f"study sets differ: {sorted(set(r1) ^ set(r2))}"
    blank = [(s, k) for s in common for k in ITEMS if not r2[s][k]]
    lines, dis, A, B = [], [], [], []
    for k in ITEMS:
        a = [r1[s][k] for s in common if r2[s][k]]
        b = [r2[s][k] for s in common if r2[s][k]]
        A += a
        B += b
        po, kap = kappa(a, b) if a else (float("nan"), float("nan"))
        lines.append(f"{k}: agreement {100 * po:.0f}% (n={len(a)}), kappa {kap:.2f}")
        dis += [dict(study_no=s, item=k, reviewer1=r1[s][k], reviewer2=r2[s][k], reviewer1_quote=r1[s][k + "_quote"],
                     reviewer2_comment=r2[s]["comment"], settled="", reason="")
                for s in common if r2[s][k] and r1[s][k] != r2[s][k]]
    po, kap = kappa(A, B)
    lines.append(f"Overall: agreement {100 * po:.0f}% ({len(A)} judgements), kappa {kap:.2f}")
    sa = [s for s in common if all(r2[s][k] for k in ("N1", "N2a", "N2b", "N2c"))]
    lines.append(f"SA10 high-risk classification agrees for {sum(high_risk(r1[s]) == high_risk(r2[s]) for s in sa)} "
                 f"of {len(sa)} studies")
    if blank:
        lines.append(f"Reviewer 2 left {len(blank)} cells blank (excluded from agreement)")
    with open(os.path.join(OUT, "rob_disagreements.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dis[0]) if dis else ["study_no"])
        w.writeheader()
        w.writerows(dis)
    open(os.path.join(OUT, "rob_agreement.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"{len(dis)} disagreements -> data_analysis/rob_disagreements.csv")


def finalise():
    r1 = list(csv.DictReader(open(os.path.join(OUT, "rob_reviewer1.csv"), encoding="utf-8")))
    res = os.path.join(OUT, "rob_resolutions.csv")
    settled = {}
    if os.path.exists(res):
        for r in csv.DictReader(open(res, encoding="utf-8")):
            if r["settled"]:
                assert r["settled"] in ALLOWED[r["item"]], r
                settled[(r["study_no"], r["item"])] = (r["settled"], r["reason"])
    out = []
    for r in r1:
        f = dict(study_no=r["study_no"], author_year=r["author_year"])
        for k in ITEMS:
            f[k] = settled.get((r["study_no"], k), (r[k], ""))[0]
        f["high_risk_sa10"] = high_risk(f)
        f["status"] = "final (reconciled)" if os.path.exists(res) else "provisional (Reviewer 1 only)"
        out.append(f)
    with open(os.path.join(OUT, "rob_final.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"rob_final.csv: {len(out)} studies, {len(settled)} settled answers applied, "
          f"{sum(r['high_risk_sa10'] == 'HIGH' for r in out)} at high risk (SA10)")


if __name__ == "__main__":
    cmd = sys.argv[1]
    sys.exit(assemble(sys.argv[2:]) if cmd == "assemble" else compare(sys.argv[2]) if cmd == "compare" else finalise())
