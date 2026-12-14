# Second-reviewer check: agreement report (protocol section 10)

- **Date:** 14 December 2026.
- **Reviewer worksheet:** `second_reviewer_packet/NIHL_second_reviewer_worksheet_completed.xlsx`.
- **Comparison:** produced by `src/04_compare_second_review.py`, with field-level detail in `data_extraction/second_review_comparison.csv`.
- **Provenance: confirmed.** The first author confirmed on 14 December 2026 that Dr Savitha Balakrishna completed the worksheet herself. The file was saved from the first author's Excel account.

## Re-extraction (8 studies; unit = each master data row)

| Field | Agree / compared | % |
|---|---|---|
| n (workers) | 15/17 | 88.2 |
| cases | 12/15 | 80.0 |
| noise, high bound | 4/4 | 100 |
| noise, low bound | 3/4 | 75 |
| noise, mean | 1/4 | 25 |
| years of exposure (low/high/mean) | 13/13 | 100 |
| age | 2/4 | 50 |

**Decision rule triggered.** The protocol says that if agreement on n or cases is below 90%, double extraction is extended to all included studies. Agreement on n was 88.2% and on cases 80.0%, so double extraction must be extended. No disagreement was a misread number. They fall into the groups below.

| Study | Disagreement | Source check | Resolution |
|---|---|---|---|
| 27, 28 | Reviewer gave no row for the control groups (n = 100 and 50). | Neither paper reports a case count for its controls. | No effect on any analysis set: rows without cases are unusable. Master kept. |
| 28 | Cases: master 43/50; reviewer left blank ("no overall count reported"). | 43 = 18 moderate + 19 moderately severe + 6 severe, a derived count of loss above 40 dB. The paper prints no total. | Master kept, already flagged `low_reliability` and dropped in sensitivity analysis 4. Noise of 106 dB is cited from the literature in both extractions, so neither uses it. |
| 33 | Control cases: master 15 (30%); reviewer 14 (28%). | The paper reports both: 30% for its primary "PTA-4 or HFA-4" definition, and 14 by HFA-4 alone (Table V). | A definition choice, not an error. Master kept the paper's primary definition; the HFA-4 value goes in the notes. |
| 43 | Noise: master used Leq 98.7 / 101.4 dB; reviewer used the "average noise level" 79.3 / 90.2 dB. | The abstract reports both. | Master kept: protocol section 7 uses the reported Leq. The arithmetic average is recorded in the notes. An added sensitivity analysis using the average needs your approval, and would be logged in DEVIATIONS. |
| 27 | Noise low bound: master 85; reviewer 83. | Both are printed: 83–105 dB across departments (Setting); 85–105 dB for the exposed subjects (Conclusion). | Master kept, because 85 describes the workers studied. |
| P43073918 | Cases: master 234 (computed); reviewer blank. | The paper gives 70% of 335. | Master kept; the value is labelled computed. |
| 23, 33 | Age: the reviewer's 46.35 for study 23 is the mean age of the 57 cases, not all workers (her own note says so); she left study 33's control age blank. | — | Master kept. |

## Re-screening (4 excluded studies)

- **Agreement:** 3 of 4 (75%). Cohen's κ = 0.00. κ is uninformative here: all four sampled studies were excluded by the master, so the master's decisions have no variance.
- **Disagreement: PMID 36408437 (2022 tea-factory pilot).**
  - **Master:** excluded as a duplicate of PMID 42891279 (2026).
  - **Reviewer:** included, because overlap of participants is not established.
  - **Source check:** the 2026 paper says it "extended the earlier pilot investigation to six black tea-processing factories" (data collected February 2022 to April 2025). It does not say whether the pilot factory or its workers are among the six.
  - **Proposal:** keep it excluded in the primary analysis, to avoid double counting a likely-overlapping workforce, and add a sensitivity analysis that includes it. This needs your approval, and would be logged in DEVIATIONS.

## Errors the second review found in the master

- **Study 19 (Ramalingam 2024)** is a hospital-attendee convenience sample: "All the consultation workers who visited the hospital during the study period were included". It meets exclusion rule 4 and was wrongly included.
  - **Fix:** corrected in `extraction_master_v2.csv`; v1 is untouched.
  - **Logged:** in `docs/DEVIATIONS.md` (no pooled results seen).
  - **New counts:** 34 included and 20 excluded studies, 127 included rows.
  - **Effect on the analysis sets:** dose rows are unaffected, because study 19 had no noise measure. The exposure-years set loses its 5 rows.

## Next step required by the protocol

Double-extract the remaining 23 primary included studies that were not in the sample. The second extraction must be by the same person who did this check, and stay blind to the master.

## Decisions (14 December 2026)

Both proposed sensitivity analyses were approved and are logged in `docs/DEVIATIONS.md`, with no pooled results seen:
- **Sensitivity analysis 14:** include the 2022 tea-factory pilot (PMID 36408437).
- **Sensitivity analysis 15:** use study 43's arithmetic-average noise levels instead of its Leq.

The primary analysis is unchanged.

# Round 2: full double extraction of the remaining 23 studies (14 December 2026)

- **Worksheet:** `second_reviewer_packet_round2/NIHL_round2_double_extraction_completed.xlsx` (134 rows).
- **Provenance: confirmed.** The first author confirmed on 14 December 2026 that Dr Savitha Balakrishna completed round 2 herself. The file was saved from the first author's Excel account.
- **Comparison:** `src/07_compare_round2.py`; detail in `data_extraction/second_review_round2_comparison.csv`, plus `second_review_round2_unmatched.csv` for reviewer rows with no master partner.
- **How rows were paired:** by group-label words, not by n. Six pairings were set by hand where the words misled (listed in the script).

## Agreement

| Basis | Workers (n) | Cases |
|---|---|---|
| All master rows; a group the reviewer did not enter counts as a disagreement | 94/111 (84.7%) | 67/102 (65.7%) |
| Rows where both of us entered a value | **94/94 (100%)** | **67/69 (97.1%)** |

No number was misread by either extractor. Every disagreement is a group one of us left out, or a judgement about what counts as a case.

Noise, years and age agree less: 40–73% on bounds, 4–20% on means. These differences are conventions, not readings:
- I repeated a study's noise range on each of its subgroup rows; she put it on the total row only.
- She left most of the mean-years and mean-age values in the tables blank.

## Disagreements, checked against the papers

| Study | Master | Reviewer | Source check | Outcome |
|---|---|---|---|---|
| 11 Subramaniam 2024 | Cases by years of service 2/30/50/22 | Blank ("subgroup cases not reported") | Table 3 prints them. They sum to 104, against 88 cases overall. | Master kept, already flagged unreliable |
| 24 Ranga 2014 | Cases by job 4/22/12 | Blank ("unavailable") | The text gives counts of notch and high-frequency loss by job; the master summed them | Master kept (derived count) |
| 35 Singh AK 2019 | Cases by craft (hearing handicap >5%) | Blank ("handicap ≠ case count") | Table 7 gives the counts | Master kept; definition coded "other" |
| P38528033 Manar 2024 | 76/150 (NIOSH criterion) | Blank | Observed total in Table 7 (a model-validation table) | Master kept |
| 22 Ghugare 2014 | 31/31 (BERA: 7 mild + 24 moderate) | Blank (no PTA case count) | Text: "Out of 31 cases, mild hearing loss … 7 … moderate … 24" | Master kept; BERA definition coded "other" |
| 15 Adhikari 2016 | Blank | 48/54, calculated | Left/right/both categories may overlap; both extractors flagged that | Left blank, because the count is not stated |
| 38 Patel 2007 | Mid-frequency: 39/70, 67/90 | High-frequency: 35/70, 66/90 | The paper reports both; neither is called primary | Master kept; alternative recorded in notes |
| 40 Tripathy 2017, charge man | Noise 75–90 dB(A) | 90–110 | Text: charge men are in the 75–90 group; 90–110 is operators | Master kept |
| 14 Nair 2009 | 12 rows by trade | Not entered | Table 2 prints them | Master kept |
| 40 Tripathy 2017 | Operators split by years only | All workers split by years (summed across jobs) | Table 5 splits every occupation by years | **Master incomplete: fixed** (below) |

The reviewer also entered splits that the master did not: totals, and age bands for studies 18, 24 and 42. No planned analysis uses age-only splits, so they are not added.

## Change to the master from round 2

- **Study 40, Table 5:** 20 occupation × years rows added for charge man, foreman, GET, technician, SRM and blaster. v1 had taken only the operators' rows.
  - **Check:** each occupation's cells sum to its Table 5 total and case count; the script asserts this.
  - **Where:** in `extraction_master_v2.csv` via `src/05_apply_review_corrections.py`; logged in `docs/DEVIATIONS.md`.
  - **New totals:** 147 included rows. The exposure-years set grows to 52 rows with case counts.

## Status

Double extraction is complete for every included primary study (8 in round 1, 23 in round 2). Every disagreement is resolved above. The analysis can start from `extraction_master_v2.csv`.

