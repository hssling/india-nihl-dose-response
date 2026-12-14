"""Apply corrections found during the second review to the deposited master sheet.

extraction_master_v1.csv is the deposited snapshot (protocol v1, Zenodo 10.5281/zenodo.25159074) and is never
edited. This script writes extraction_master_v2.csv = v1 + the corrections below. Each correction is also
logged in docs/DEVIATIONS.md with its date and whether any pooled result had been seen (none had).
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data_extraction")

# study_no -> (new include value, reason). Verified against the source text by the first reviewer.
STUDY_CORRECTIONS = {
    "19": ("no", "rule 4: hospital-attendee convenience sample ('All the consultation workers who visited the "
                 "hospital during the study period were included'); flagged by second reviewer 2026-12-14"),
}

# (study_no, field) -> (new value, reason). Metadata only; no data values change.
FIELD_CORRECTIONS = {
    ("22", "first_author"): ("Ghugare", "publisher (Crossref) author order lists Ghugare BW first; Basu 2022 cited "
                                        "the paper as Aboobackr R, Ghugare BW, Dinkar MR"),
    ("35", "year"): ("2019", "publication year of the print issue (Ergonomics 2019;62(1):88-102, Crossref); 2018 was "
                             "the online-first year. Found while building the reference list, 2026-12-14"),
}

# Rows the master left out, found in round 2 of the second review (2026-12-14). Study 40 (Tripathy 2017) Table 5 splits
# every occupation by years worked; v1 extracted the operators only. Non-empty cells for the other occupations, read
# from Table 5 (employees, ONIHL yes). Each occupation's cells sum to its Table 5 total and case count (checked below).
# Inclusion criterion was >3 years in the mine, so the '<5' band is 3-5 years.
STUDY40_TABLE5 = {   # occupation: ([(years_low, years_high, employees, yes)], (total, total_yes), noise band)
    "Charge man": ([(15, 20, 7, 0), (20, 25, 6, 0), (25, 30, 24, 10), (30, 35, 16, 12), (35, 40, 5, 5)], (58, 27), (75, 90)),
    "Foreman": ([(5, 10, 3, 0), (10, 15, 9, 0), (15, 20, 5, 0), (20, 25, 3, 0), (25, 30, 4, 3)], (24, 3), (75, 90)),
    "GET": ([(3, 5, 11, 0), (5, 10, 1, 0)], (12, 0), (75, 90)),
    "Technician": ([(3, 5, 15, 0), (5, 10, 37, 0), (10, 15, 23, 2), (15, 20, 11, 4), (25, 30, 3, 3), (30, 35, 3, 3)],
                   (92, 12), (75, 90)),
    "SRM": ([(15, 20, 2, 0)], (2, 0), (75, 90)),
    "Blaster": ([(10, 15, 2, 0)], (2, 0), (110, 115)),
}


# Final extraction check (docs/FINAL_EXTRACTION_CHECK_FOR_RESOLUTION.md), all recommendations approved by the authors
# on 2026-12-14. (study_no, group_label prefix, expected number of matching rows, changes, item). Changes: field -> new
# value; "+flag"/"-flag" -> add/remove a flag token; "note" -> text appended to notes.
FINAL_CHECK_EDITS = [
    # A1 analysis-set flags (protocol section 6: one primary partition per study; noise partition for the dose set)
    ("05", "Ginning+pressing workers, all exposed", 1, {"-flag": "overlaps_other_rows"}, "A1"),
    ("09", "Area:", 5, {"-flag": "overlaps_other_rows"}, "A1"),
    ("11", "All power loom weaving workers", 1, {"-flag": "overlaps_other_rows"}, "A1"),
    ("11", "Service", 4, {"+flag": "overlaps_other_rows"}, "A1"),
    ("14", "Trade:", 12, {"-flag": "overlaps_other_rows"}, "A1"),
    ("18", "Workplace noise", 2, {"-flag": "overlaps_other_rows"}, "A1"),
    ("18", "Years of work", 2, {"+flag": "exposure_years_stratum"}, "A1"),
    ("P42891279", "", 7, {"-flag": "overlaps_other_rows"}, "A1"),
    # A1 (found while applying): control rows with no years data wrongly flagged as years strata
    ("22", "Controls (no noise exposure)", 1, {"-flag": "exposure_years_stratum"}, "A1"),
    ("25", "Age/sex-matched controls", 1, {"-flag": "exposure_years_stratum"}, "A1"),
    ("28", "Controls (no noise exposure)", 1, {"-flag": "exposure_years_stratum"}, "A1"),
    # A1 (found on re-check): study 42 service strata, only the first of four carried the years flag
    ("42", "Traffic constables", 4, {"+flag": "exposure_years_stratum"}, "A1"),
    # A2-A4 noise values that are not measurements of the group
    ("22", "Stone cutting workers", 1, {"noise_metric": "not_measured",
     "note": "85 dB is the inclusion criterion ('exposure to noise >85 dB at workplace'), not a measurement."}, "A2"),
    ("P23634321", "", 2, {"noise_metric": "not_measured",
     "note": "Noise value is the shipyard-wide survey average (65 dB, SD 15; unit dB), not the group's exposure; "
             "welders worked in pockets 'beyond 90 dB'."}, "A3"),
    ("40", "Blaster", 2, {"noise_low_dBA": "", "noise_high_dBA": "", "noise_metric": "not_measured",
     "note": "110-115 dBA are peak levels met 'only few seconds', not an 8-h level; blanked."}, "A4"),
    # A5-A7
    ("28", "Textile workers (exposed)", 1, {"hl_definition": ">40 dB HL (moderate or worse, WHO grades: 18 moderate + "
     "19 moderately severe + 6 severe); mild 26-40 dB count not printed, so prevalence >25 dB unknown"}, "A5"),
    ("41", "Mill workers, exposure <=10 y", 1, {"exposure_years_low": "2",
     "note": "Lower bound 2 y ('years of service ranged from 2 to 47')."}, "A6"),
    ("06", "Exposed workers", 1, {"prev_hl_pct": "",
     "note": "Paper: 'over 90%' with medium/high-frequency loss; no count, so prevalence blanked."}, "A7"),
    # B1 one rule where low/mid/high binaural averages are reported with none primary: high-frequency average
    ("05", "Ginning+pressing workers, all exposed", 1, {"n_hl": "188", "prev_hl_pct": "94",
     "hl_definition": "Binaural high-frequency average >25 dB HL (94%; low-frequency 96%, mid 97%)",
     "note": "B1 rule: high-frequency band used; n_hl computed 0.94 x 200. Control 22% band not stated."}, "B1"),
    ("38", "Dana bazaar", 1, {"n_hl": "35", "prev_hl_pct": "50"}, "B1"),
    ("38", "Dal mill workers", 1, {"n_hl": "66", "prev_hl_pct": "73"}, "B1"),
    ("38", "Control subjects", 1, {"n_hl": "8", "prev_hl_pct": "15"}, "B1"),
    ("38", "", 3, {"hl_definition": "Binaural high-frequency average (3,4,6,8 kHz) >25 dB HL (Table 3)",
     "note": "B1 rule: high-frequency band used (DB/DM/CS 50/73/15%); mid 56/74/15, low 70/91/60. n_hl computed."}, "B1"),
    # B2-B4
    ("4", "Exposed >90 dB", 1, {"noise_metric": "not_measured",
     "note": "'>90 dB' is a classification at the permissible limit; no measured level reported."}, "B2"),
    ("09", "Area: Work zone W", 1, {"noise_mean_dBA": "75.28",
     "note": "Mean computed as the average of the 7 sub-area Leq means in Table 3 (78.72, 86.19, 78.76, 60.16, "
             "70.28, 67.82, 85.03)."}, "B3"),
    ("24", "Office workers", 1, {"is_control": "1"}, "B4"),
]


def apply_final_check(rows):
    n = 0
    for sno, prefix, expect, changes, item in FINAL_CHECK_EDITS:
        hit = [r for r in rows if r["study_no"] == sno and r["include"] == "yes" and r["group_label"].startswith(prefix)]
        assert len(hit) == expect, (sno, prefix, len(hit), expect)
        for r in hit:
            flags = [f for f in r["flags"].split(";") if f]
            for k, v in changes.items():
                if k == "+flag" and v not in flags:
                    flags.append(v)
                elif k == "-flag" and v in flags:
                    flags.remove(v)
                elif k == "note":
                    r["notes"] = (r["notes"] + " " if r["notes"] else "") + f"[{item} 2026-12-14] {v}"
                elif k not in ("+flag", "-flag"):
                    r[k] = v
            r["flags"] = ";".join(flags)
            n += 1
    return n


def study40_rows(template):
    out = []
    for occ, (cells, (tot, tot_yes), (lo, hi)) in STUDY40_TABLE5.items():
        assert sum(c[2] for c in cells) == tot and sum(c[3] for c in cells) == tot_yes, occ
        for ylo, yhi, n, yes in cells:
            r = dict(template)
            r.update(group_label=f"{occ} | exposure {ylo}-{yhi} y", n=str(n), n_hl=str(yes),
                     prev_hl_pct=f"{100 * yes / n:.1f}", noise_low_dBA=str(lo), noise_high_dBA=str(hi),
                     exposure_years_low=str(ylo), exposure_years_high=str(yhi), batch="R2",
                     evidence=f"Table 5: {occ}, duration {ylo if ylo != 3 else '<'}{'' if ylo == 3 else '-'}"
                              f"{yhi} y: employees {n}, ONIHL yes (>25 dB) {yes}",
                     notes=f"OVERLAPS the {occ} occupation row (same workers split by years worked). Added 2026-12-14 "
                           f"after round 2 of the second review; v1 extracted operators only. Noise = occupation band "
                           f"from text. prev computed.")
            out.append(r)
    return out


def main():
    rows = list(csv.DictReader(open(os.path.join(D, "extraction_master_v1.csv"), encoding="utf-8")))
    changed = 0
    for r in rows:
        if r["study_no"] in STUDY_CORRECTIONS:
            inc, why = STUDY_CORRECTIONS[r["study_no"]]
            if r["include"] != inc:
                r["include"], r["exclusion_reason"] = inc, why
                changed += 1
    for r in rows:
        for (sno, field), (val, _why) in FIELD_CORRECTIONS.items():
            if r["study_no"] == sno and r[field] != val:
                r[field] = val
                changed += 1
    tpl = next(r for r in rows if r["study_no"] == "40" and r["group_label"].startswith("Operator | exposure 5-10"))
    new = study40_rows(tpl)
    i = max(k for k, r in enumerate(rows) if r["study_no"] == "40")
    rows[i + 1:i + 1] = new
    changed += len(new)
    changed += apply_final_check(rows)
    out = os.environ.get("NIHL_MASTER_V2_OUT", os.path.join(D, "extraction_master_v2.csv"))
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    inc = [r for r in rows if r["include"] == "yes"]
    print(f"rows changed: {changed} | included studies {len({r['study_no'] for r in inc})}, "
          f"excluded {len({r['study_no'] for r in rows}) - len({r['study_no'] for r in inc})}, "
          f"included rows {len(inc)} | written {out}")


if __name__ == "__main__":
    main()
