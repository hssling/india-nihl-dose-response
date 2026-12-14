# Final extraction check: items for resolution

- **Date:** 14 December 2026.
- **Scope:** `data_extraction/extraction_master_v2.csv` (34 studies, 147 included rows), after both rounds of double extraction.
- **No pooled results have been seen.**

## Checks run

1. **Automated audit** (`src/08_final_extraction_audit.py`, output `data_extraction/final_audit_findings.csv`). Every row was checked for:
   - every number found word-for-word in its source;
   - arithmetic (stated % against cases ÷ n);
   - ranges (low ≤ mean ≤ high, plausible values);
   - a hearing-loss definition present wherever cases are entered.
2. **Structure check.** Do the rows of each study form the analysis sets the protocol (section 6) defines?
   - **Dose set:** the noise-level partition.
   - **Years set:** rows flagged `exposure_years_stratum`.
   - **Prevalence set:** one exposed total per study.
3. **Independent third check.** A separate reviewer (an AI subagent, run blind to both human rounds) re-read the source for all 88 rows that have both noise and cases.
4. **Re-check of every round-1 and round-2 disagreement** against the paper, with quotes (see `SECOND_REVIEW_AGREEMENT.md`).

## Result

Worker and case counts hold up. Apart from the derived counts already flagged, every n and case count was found in its source or recomputed correctly. The new problems are of three other kinds:
- **Row flags (A1):** the flags that decide which rows enter which analysis are wrong in six studies.
- **Noise values (A2–A4):** three noise values are not real measurements of the group they are attached to.
- **Definitions (B1):** one rule on hearing-loss definitions is needed.

**Decision (14 December 2026): all recommendations accepted by the authors and applied** (`src/05_apply_review_corrections.py`, section `FINAL_CHECK_EDITS`).

### A. Errors: recommended fix is clear

| # | Study | Problem (verified against source) | Recommended fix | Decision |
|---|---|---|---|---|
| A1 | 05 Dube, 09 Kerketta, 11 Subramaniam, 14 Nair, 18 Norman, P42891279 Bandyopadhyay 2026 | **The flags that decide the analysis sets are inconsistent.** Six problems:<br>• **11:** the "all workers" row (88/123) is flagged as overlapping, but the unreliable service-year rows (which sum to 104/123) are not. The prevalence set would sum the wrong rows.<br>• **05, 09, 14:** every row is flagged as overlapping, so there is no primary set.<br>• **18:** the years-of-work rows lack the `exposure_years_stratum` flag, so the years model would miss them.<br>• **P42891279:** the process-room rows are flagged as overlapping although they partition the 312 workers (sums check: 273 exposed + 39 office; cases 86 + 4 = 90). | Set the primary partition per protocol:<br>• **05:** all-exposed row.<br>• **09:** work-zone rows (the noise partition).<br>• **11:** all-workers row; service rows flagged overlap + low reliability.<br>• **14:** trade rows (they sum to 1,000 and 229).<br>• **18:** noise-class rows; years rows gain `exposure_years_stratum`.<br>• **P42891279:** room rows unflagged. | Accepted |
| A2 | 22 Ghugare 2014 | Noise "85 dB(A)" is the **inclusion criterion** ("exposure to noise >85 dB at workplace were included"), not a measurement. | Mark noise `not_measured` (drops out of the dose set; stays in the prevalence set as a BERA, "other"-definition study) | Accepted |
| A3 | P23634321 Bhumika 2013 | Noise 65 dB is the **shipyard-wide survey average** ("average noise level of the shipyard was 65 dB (SD: 15 dB)"). The welders worked in pockets "beyond 90 dB". It is not the welders' exposure, and the unit is dB, not dB(A). | Mark noise `not_measured` for both groups (drops out of the dose set) | Accepted |
| A4 | 40 Tripathy 2017, blasters (2 workers) | 110–115 dB(A) are peak levels the blasters meet "only few seconds", not an 8-hour level. As entered, they give the highest dose in the study to 2 workers with 0% hearing loss. | Blank the blasters' noise (out of the dose set; still counted in the study total) | Accepted |
| A5 | 28 Tekriwal | The 43/50 count is moderate-or-worse loss (>40 dB): 18 + 19 + 6. The number with mild loss (26–40 dB) is never printed, so prevalence above 25 dB is unknown. | Relabel the definition ">40 dB (moderate or worse)", coded "other". Already flagged low reliability; its noise is not measured, so it is not in the dose set. | Accepted |
| A6 | 41 Narasimhan 2022 | Lowest years for the ≤10-year band entered as 1; paper: "years of service ranged from 2 to 47". | Set to 2 | Accepted |
| A7 | 06 Singh LP 2012 | Prevalence "90" stored with no case count. The paper says "over 90%… showed hearing loss in the… medium and higher frequencies". That is approximate, and no count is given. | Blank the prevalence (unusable without a count); keep it in notes | Accepted |

### B. Judgement calls: options and a recommendation

| # | Study | Issue | Options | Recommendation | Decision |
|---|---|---|---|---|---|
| B1 | 05 Dube, 38 Patel | **The papers give three averages (low, mid, high frequency) and name none as primary.** We have been inconsistent: 05 was taken at low frequency (96%), and 38 at mid-frequency (56% / 74%; Savitha took high). | (a) one rule for all such papers: **high-frequency average** (3–8 kHz), which maps cleanly to the protocol's "high-frequency" category and is the most noise-specific; (b) mid-frequency; (c) leave as is | **(a).** 05 → 188/200 (94%); 38 → dana bazaar 35/70 (50%), dal mill 66/90 (73%), controls 8/50 (15%) | Accepted |
| B2 | 4 Dasgupta 2009 (abstract only) | The exposed group is "above 90 dB", a classification at the permissible limit with no measured level reported. The abstract mentions three exposure levels, but the sheet has two groups. | (a) `not_measured` for the dose set; (b) keep as a range with only a lower bound | **(a)**: it stays in the prevalence set | Accepted |
| B3 | 09 Kerketta, work zone W | Noise was entered as the lowest and highest single readings across 7 sub-areas (54.79–100.56). The other zones carry a mean Leq. | (a) set W's mean to the average of the 7 sub-area mean Leqs (75.3, computed), keeping the extremes as the range; (b) leave as is (midpoint 77.7) | **(a)**, so all five zones are on the same footing | Accepted |
| B4 | 24 Ranga 2014, office workers | Coded as exposed (is_control 0), though described as the low-noise reference (64.8 / 69.4 dB(A)). Other studies code office groups as controls. | (a) set is_control = 1; (b) keep | **(a)**: noise is still recorded, so it can still enter the dose set if the model uses reference groups | Accepted |
| B5 | 08 Oliveira 2014 | 116/314 = 36.9%; the paper states 38.16%, which matches 116/304. No 304 appears in the paper. | (a) keep 116/314 (counts as printed); (b) use 304 | **(a)**, with the discrepancy noted | Accepted |
| B6 | P43073918 Tank 2026 | Only "70% of 335" is printed, so 234 is derived. The diabetic / non-diabetic percentages imply 232–234. | Keep 234, labelled derived (±1) | Keep | Accepted |
| B7 | 15 Adhikari 2016 | 48/54 only if the left, right and both-ears categories do not overlap; the paper does not say. | (a) leave blank (primary); (b) use 48/54 | **(a)** | Accepted |

### C. Noted, no change to the sheet (handled in risk-of-bias and existing sensitivity analyses)

- **Noise measured in the area, not on the worker** (studies 09, 11, 18, 23, 33, 36, 41, 42), or as machine levels (33, 36, 40):
  - covered by the noise-measurement-quality subgroup;
  - covered by sensitivity analysis 6, which treats range-only noise as uncertain.
- **Definitions that are not pure-tone averages:** 4 kHz alone (09), any single frequency (10, 14, 27), hearing handicap (35), BERA (22), undefined (4, 42, 43), any sensorineural loss after tuning-fork screening (18). Covered by the definition covariate and by sensitivity analysis 8, which restricts to the pure-tone average.
- **Ceiling prevalences:** 27 (100/100) and 25 (84%). Study 27's Table 4 compares mean thresholds between 85–95 and 95–105 dB groups, but gives no counts per group, so nothing more can be extracted.
- **Study 40 double counting:** the years rows are flagged as overlapping and never summed with the job rows. The flag is correct.
- **Manar 2024:** 76 cases (NIOSH, Table 7) against 77 in Table 8's exposure bins. Kept at 76.

## After the decisions

- The agreed fixes go into `src/05_apply_review_corrections.py`, so v1 stays frozen.
- Each fix is logged in `docs/DEVIATIONS.md`.
- `src/08_final_extraction_audit.py` is re-run to confirm a clean structure before analysis.

## Applied (14 December 2026)

- **All of A1–A7 and B1–B7 are applied:** B5–B7 by leaving the values unchanged.
- **Three further flag errors** of the A1 kind were found while applying and fixed:
  - controls with no years data flagged as years strata in studies 22, 25 and 28;
  - three of the four service strata in study 42 not flagged as years strata.
- **New audit checks.** `src/08_final_extraction_audit.py` now also checks:
  - that flags match labels;
  - that no years-flagged row lacks years values;
  - that every study with exposed cases has a prevalence row.
- **Re-run result:** 0 flag findings. The only remaining findings are the accepted ones (08 stated %, 3 computed values, no definitions for the 4 studies taken from the 2022 review, study 14 controls in the years count).
- **Analysis sets now:**
  - **Prevalence:** 32 studies.
  - **Dose:** 55 rows from 19 studies.
  - **Years:** 56 rows from 8 studies.

