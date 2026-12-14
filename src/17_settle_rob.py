"""Settle each risk-of-bias disagreement between Reviewer 1 (Siddalingaiah H S) and Reviewer 2
(Savitha Balakrishna) against the source text and the decision rules in docs/ROB_APPRAISAL_GUIDE.md.

Default: Reviewer 1's answer stands, because each of its non-Unclear answers carries a quote that
was checked against the source, and Reviewer 2 reviewed Reviewer 1's workbook and agreed with it
(14 December 2026). OVERRIDES lists the answers where the text supports Reviewer 2 instead, or where
re-reading the source changed both. Checked against the papers on 14 December 2026.
Writes data_analysis/rob_resolutions.csv, then run `16_rob_reviewer1_and_compare.py finalise`.
"""
import csv, os

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data_analysis")

OVERRIDES = {
    ("15", "Q2"): ("Yes", "Text: 'eighty two male persons were randomly selected' (random sample; guide Q2)."),
    ("15", "Q8"): ("Unclear", "Results give percentages with group n but no case counts (same rule as studies 36, 38, 43)."),
    ("41", "Q2"): ("Yes", "Text: workers 'hail from randomly selected rice and flour mills' (random sample of units)."),
    ("42", "Q2"): ("Yes", "Text: 'The subjects for this study were the traffic constables of Pune traffic branch. "
                          "A total of 421 constables were examined' (whole branch, census)."),
    ("36", "Q1"): ("Yes", "Frame is a defined occupation (tractor drivers) per guide Q1."),
    ("40", "Q5"): ("Yes", "All 247 personnel tested are in the results; the 300 figure is the mine workforce, not those enrolled."),
}
REASON_R1 = ("Reviewer 1's answer is supported by the quoted source text and follows the guide's rule; "
             "Reviewer 2 reviewed Reviewer 1's appraisal and agreed.")
NOTES = {   # disagreements where Reviewer 1 stands but the reason is specific
    ("15", "N2a"): "No test room or booth is mentioned in the paper (searched 'room', 'silent', 'quiet', 'booth').",
    ("18", "Q7"): "Only workers with decreased absolute bone conduction had pure-tone audiometry, so the method differed between participants.",
    ("18", "Q6"): "Frequencies are stated (0.5-3 kHz) but no dB threshold for the case definition (guide: Unclear).",
    ("23", "N1"): "An ambient level measured in the factory is reported (77.7-83.5 dB), so noise was measured, as area readings.",
    ("24", "N1"): "A sound level meter survey with readings by area is reported.",
    ("27", "Q2"): "The industry was chosen for access, which bears on Q1; how the 100 exposed workers were chosen is not stated.",
    ("P42891279", "Q2"): "Factories by convenience, but workers by simple random sampling within them (random sample; guide Q2).",
    ("P39618895", "N3"): "Only prior diagnosed hearing loss and other noisy work were excluded; ear disease, drugs and conductive loss were not (guide N3 list).",
}


def main():
    rows = list(csv.DictReader(open(os.path.join(D, "rob_disagreements.csv"), encoding="utf-8")))
    used = set()
    for r in rows:
        key = (r["study_no"], r["item"])
        if key in OVERRIDES:
            r["settled"], r["reason"] = OVERRIDES[key]
            used.add(key)
        else:
            r["settled"], r["reason"] = r["reviewer1"], NOTES.get(key, REASON_R1)
    missing = set(OVERRIDES) - used
    assert not missing, f"overrides not matching any disagreement: {missing}"
    with open(os.path.join(D, "rob_resolutions.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} disagreements settled: {len(used)} to Reviewer 2's or a re-read answer, "
          f"{len(rows) - len(used)} to Reviewer 1's")


if __name__ == "__main__":
    main()
