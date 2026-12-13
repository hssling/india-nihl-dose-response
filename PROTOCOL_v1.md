# Occupational noise level, exposure duration and hearing loss among Indian workers: protocol for a systematic review and Bayesian dose–response meta-analysis

**Version:** 1.0 (deposited 13 December 2026)
**Authors:** Siddalingaiah H S (Department of Community Medicine, Shridevi Institute of Medical Sciences and Research Hospital, Tumakuru, India; ORCID 0000-0002-4771-8285); Savitha Balakrishna (Department of Otorhinolaryngology, Shridevi Institute of Medical Sciences and Research Hospital, Tumakuru, India)
**Contact:** through the GitHub repository's issue tracker.

---

## 0. Status of this deposit: read this first

- **What this deposit is.** It is a time-stamped public record of the analysis plan, archived as a GitHub release (`v0.1.0-protocol`) with a Zenodo DOI. It is **not** an entry in a formal registry such as PROSPERO or OSF Registries, and it was not peer reviewed.
- **Why there is no PROSPERO record.** PROSPERO does not accept reviews in which data extraction has started. Here extraction was complete before this protocol was written.
- **What had been done before deposit:**
  1. Searches: PubMed, Europe PMC, Crossref, and the reference list of the earlier Indian review (Basu et al. 2022).
  2. Full-text retrieval.
  3. Screening and data extraction. The master sheet `data_extraction/extraction_master_v1.csv` holds 35 included studies (132 data rows) and 19 excluded studies, each with a coded reason.
  4. Automated checks of the extraction: every extracted number was located verbatim in its source text, and every prevalence was checked against its count and denominator.
- **What had not been done before deposit.** No pooled estimate, model fit, dose–response curve, heterogeneity statistic or publication-bias test had been computed or seen by either author. No analysis code beyond the extraction checker and the merge script existed.
  - The only pooled figure the authors had seen is the earlier review's pooled prevalence (0.49, 95% CI 0.22–0.76; Basu et al. 2022), which is published.
  - The authors necessarily saw each individual study's own reported results during extraction.
- **Consequence for readers.** The eligibility rules and extraction were not blind to study results. The model specification, sensitivity analyses and decision rules below were fixed before any synthesis. Any change after this date will be listed, with its date and reason, in `docs/DEVIATIONS.md` and reported in the paper.

## 1. Background and rationale

- **Earlier work.** The only Indian synthesis (Basu et al. 2022, *Indian J Community Med*) pooled a single prevalence across 22 studies (49%, 95% CI 22–76%). It did not relate hearing loss to how loud or how long the exposure was. A pooled prevalence that wide cannot inform a noise limit.
- **Indian noise rules.** The Occupational Safety, Health and Working Conditions Code 2020 and its state rules keep an 8-hour limit of **90 dB(A)**.
  - The state rules checked (Tamil Nadu OSH&WC Rules 2022, Schedule XXVIII) define "high noise" as **85 dB(A)** or above.
  - The same rules say exposure "of less than 90 dBA may be ignored", and require audiometry only above the 90 dB(A) limit.
  - Most international standards use an 85 dB(A) action level.
- **The policy question.** Workers in the 85–90 dB(A) band are therefore legally compliant and unmonitored. **How much hearing loss does this band cause among Indian workers over a working life?**

## 2. Review questions

1. **Primary.** Among Indian workers, how does the prevalence of audiometric hearing loss change with measured workplace noise level, in dB(A)?
2. **Secondary.**
   - a. How does prevalence change with years of noise exposure?
   - b. How large is the excess prevalence attributable to working at 90 rather than 85 dB(A) (and at 85 rather than 80 dB(A)) for 10 and 20 years?
   - c. How do Indian prevalences compare with those predicted by the international ISO 1999:2013 model for the same noise level, duration and age?
   - d. What is the pooled prevalence among noise-exposed Indian workers, and how much does it vary across sectors and hearing-loss definitions?

## 3. Eligibility criteria

These are coded in `src/02_merge_extraction.py` and applied at study level. A study is included if all of the following hold:

1. **Population:** a workforce or workplace-based sample of workers in India. The study site must be in India.
2. **Outcome measurement:** hearing measured by audiometry. That means pure-tone audiometry, or BERA or OAE if a hearing-loss prevalence is reported.
3. **Outcome reported:** a hearing-loss prevalence or count for at least one occupational group.

A study is excluded for any of these reasons:

- **No audiometry:** questionnaire, self-report or noise survey only.
- **No usable outcome:** only mean thresholds, or no group-level prevalence or count.
- **Site outside India.**
- **Clinic sample:** hospital or clinic attendee samples. These are selected patients, not workforces.
- **Acute trauma:** acute acoustic or blast trauma.
- **Duplicate publication of the same workforce.** The larger, more complete report is kept.
  - Kerketta 2012 (study 39) duplicates study 09.
  - The 2022 tea-factory pilot (PMID 36408437) duplicates PMID 42891279.

There are no language or date restrictions.

**Abstract-only and secondary-source studies.**
- **Abstract only:** studies whose full text could not be obtained are included if the abstract reports n, noise and prevalence. These are studies 4, 36 and 43.
- **Secondary source:** four studies (29–32) had neither full text nor abstract available. They enter only the descriptive prevalence pool, using counts from Basu et al. 2022, Table 2.

## 4. Information sources and search (completed before deposit)

- **Databases:**
  - PubMed: India × occupational noise × hearing loss/audiometry. The search script is `search/nihl_search.py` and the records are `search/pubmed_records_2026-12-13.json`.
  - Europe PMC: bulk query with India and occupational filters. Records are in `search/epmc_india.json`.
  - Crossref `query.bibliographic`, to reach Indian journals that PubMed does not index. Records are in `search/crossref_nihl.json`.
- **Backward citation search:** the included studies of Basu et al. 2022 (`search/basu2022_included_refs.json`).
- **Full texts:** retrieved through open-access routes and institutional access. Retrieval status for each study is logged in `search/FULLTEXT_REQUEST_LIST_2026-12-13.md`.
- **Not searched:** Embase, Scopus, Web of Science and IndMED were not searched (no access). This is a limitation.

## 5. Data items and extraction (completed before deposit)

- **Schema:** one row per study × exposure group, with 25 fields. The fields cover:
  - noise metric and level (mean, or low/high);
  - weighting;
  - exposure years;
  - age;
  - hearing-loss definition;
  - n, cases and prevalence;
  - hearing-protector use;
  - a verbatim evidence quote of 40 words or fewer;
  - notes.
- **Stratifications:** stratifications of the same workers (by noise area, by exposure years, by trade) are kept as separate rows and flagged `overlaps_other_rows`. They are never summed.
- **Checks:**
  - `src/01_verify_extraction.py` requires every numeric value to appear verbatim in the source text, unless the value is labelled as computed.
  - The merge script flags any row whose stated prevalence differs from cases/n by more than 1 percentage point. One such row is in the source paper itself: study 08 states 116 cases and 38.16%, but 116/314 is 36.9%. The stated count will be used.
- **Reviewers:** extraction was performed with AI assistance, and every number was checked by the script above. **Second-reviewer check:** see section 10.

## 6. Risk of bias

Both reviewers will assess every included study independently, using the JBI critical-appraisal checklist for prevalence studies. It will be adapted with three items specific to noise-induced hearing loss:

1. **Noise measurement:** dosimetry or 8-hour LAeq, versus spot sound-level readings, versus no measurement.
2. **Audiometric conditions:** sound-treated booth, calibration reported, and at least 14 hours' rest from noise before testing (to avoid temporary threshold shift).
3. **Exclusions:** exclusion of other causes of hearing loss.

Disagreements will be resolved by discussion. Risk of bias will be used in the sensitivity analysis described in section 9.

## 7. Analysis datasets (derived by rule from the master sheet)

- **Dose–response set.** Included rows with n, a prevalence or case count, and a noise level.
  - **Noise level:** the reported mean LAeq if given. Otherwise the midpoint of the reported range.
  - **Single-bound rows:** rows with only one bound (for example, "> 85 dB") are excluded from the primary analysis.
  - **Unmeasured noise:** rows whose noise level was cited from the literature rather than measured are treated as `not_measured`, and are excluded from the primary analysis.
  - **Overlapping partitions:** where a study gives overlapping partitions, the **noise-level partition** is used.
- **Exposure-years set.** Rows flagged `exposure_years_stratum`, with n and prevalence. Each stratum's years are taken as the stratum midpoint; open upper strata (for example, > 30 y) are set to the lower bound + 5 years.
- **Prevalence set.** One row per study for the noise-exposed workforce: the study's overall exposed row, or the sum of its non-overlapping exposed group rows. Controls are excluded.
- **Contrast set.** Studies reporting an unexposed or low-exposure comparison group with a case count. These give exposed-versus-comparison odds ratios.

## 8. Statistical analysis (fixed before any synthesis)

### 8.1 Primary model: noise dose–response

A Bayesian hierarchical binomial–logistic meta-regression:

- cases_ij ~ Binomial(n_ij, p_ij)
- logit p_ij = α_i + β (L_ij − 85) + Σ γ_k · definition_k + δ · (age_ij − 40)
- α_i ~ Normal(μ, τ)

Where:
- *i* indexes studies and *j* groups;
- *L* is noise in dB(A);
- the hearing-loss definition has three categories: pure-tone average (0.5–4 kHz) above 25 dB HL; high-frequency or 4-kHz notch criteria; other (including BERA);
- the age term is used only when group mean age is reported; otherwise age is omitted, and a sensitivity analysis includes it where it is available.

**Identification.** The study intercepts α_i mean that β is identified mainly from gradients **within** studies. This guards against confounding by study, such as differences in audiometry practice.

**Between- versus within-study slopes.** These are separated by splitting L into the study mean and the deviation from it. The two slopes are reported.

**Priors:**
- μ ~ Normal(0, 2.5)
- β ~ Normal(0, 0.25) per dB
- γ, δ ~ Normal(0, 1)
- τ ~ Half-Normal(1)

**Fitting.** NUTS, 4 chains, with R-hat < 1.01 and bulk effective sample size > 400 required.

**Cross-check.** A frequentist binomial GLMM (R `lme4`/`metafor`) as a cross-check.

### 8.2 Exposure-duration model

The same structure, replacing L by years of exposure, with study intercepts. The secondary specification combines level and duration as a noise immission level, NIL = L + 10·log10(years), following Burns and Robinson.

### 8.3 Policy contrast (question 2b)

From the posterior, the excess prevalence p(90 dB(A)) − p(85 dB(A)) and p(85) − p(80), at 10 and 20 years of exposure and age 40, for the pure-tone-average definition. Each is reported as a posterior median with a 95% credible interval, plus the posterior probability that the excess is greater than 5 percentage points.

### 8.4 ISO 1999 comparison (question 2c)

- **Expected prevalence.** For each dose row with level, years and age, the expected prevalence of hearing loss above 25 dB HL (pure-tone average) is computed from ISO 1999:2013, using noise-induced permanent threshold shift plus age-related threshold. Database A is used, or the standard's annex for the relevant population.
- **Comparison.** The observed-to-expected ratio is pooled in the same hierarchical framework.
- **If the standard cannot be obtained.** The comparison will use a published, peer-reviewed implementation of the ISO 1999 equations instead, cited explicitly. Coefficients will not be reconstructed from memory.

### 8.5 Pooled prevalence and contrasts (question 2d)

- **Pooled prevalence:** random-effects logit-normal model on the prevalence set, reporting τ², I² and the 95% prediction interval. Subgroups are sector, hearing-loss definition, noise measurement quality and decade of publication.
- **Contrast set:** pooled odds ratio for exposed versus comparison groups.

### 8.6 Heterogeneity and small-study effects

- **Heterogeneity:** τ and prediction intervals are the primary summaries. Sources are explored by the meta-regression covariates in 8.1 and the subgroups in 8.5.
- **Small-study effects:**
  - Contrast set: funnel plot and Egger's test, if there are at least 10 studies.
  - Prevalence set: a funnel plot of logit prevalence against its standard error, and the LFK index, both labelled exploratory. Standard small-study tests perform poorly for proportions.

## 9. Pre-specified sensitivity analyses

Each is applied to the primary model (8.1) and to the pooled prevalence (8.5):

1. Drop abstract-only rows (studies 4, 36, 43).
2. Drop secondary-source rows (studies 29–32). These affect the prevalence set only.
3. Drop the OCR-scanned study (42).
4. Drop rows flagged low reliability.
5. Restrict to studies with at least two noise levels (pure within-study evidence).
6. Treat range-only noise as measured with error, with the latent L ~ Uniform(low, high), in place of the midpoint.
7. Add single-bound noise rows at their bound.
8. Restrict to the pure-tone-average definition.
9. Drop military personnel (study 14) and the BERA-only study (22).
10. Drop studies at high risk of bias on noise measurement or audiometric conditions.
11. Random slopes: β_i ~ Normal(β, σ_β).
12. Halve and double the prior scales.
13. Leave-one-study-out influence analysis.

The main conclusion will be called **robust** if the direction of β and the sign of the policy contrast (8.3) hold in all of analyses 1–11.

## 10. Second-reviewer check (Dr Savitha Balakrishna)

**Samples.** Drawn by `random.Random(20261213)` before deposit:

- **Re-extraction:** 8 of the 31 primary included studies (25.8%):

  | Study | First author and year |
  |---|---|
  | 19 | Ramalingam 2024 |
  | 23 | Edward 2016 |
  | 27 | Goteti 2015 |
  | 28 | Tekriwal 2012 |
  | 33 | Kumar 2005 |
  | 36 | Dewangan 2023 (abstract only) |
  | 43 | Dhere 2009 (abstract only) |
  | PMID 43073918 | Tank 2026 |

  These are re-extracted independently from the source documents, blind to the master sheet.
- **Re-screening:** 4 of the 19 excluded studies:

  | Study | First author and year |
  |---|---|
  | 01 | Bedi 2006 |
  | 07 | Rice-mill noise survey (Noise Health 2008) |
  | 37 | Khadatkar 2018 |
  | PMID 36408437 | Bandyopadhyay 2022 |

**Agreement measures:**
- exact agreement on n, cases, noise level and years, field by field;
- agreement on the hearing-loss definition category;
- Cohen's κ for include/exclude.

**Decision rule.** If exact agreement on n or cases is below 90% of fields, double extraction will be extended to all included studies before analysis. All discrepancies and their resolution will be logged.

**Risk of bias** (section 6) is done by both reviewers for all studies.

## 11. Reporting

- **Guidelines:** PRISMA 2020 for the review, and MOOSE items for observational meta-analysis.
- **Certainty:** GRADE certainty for the dose–response and policy-contrast estimates.
- **Openness:** code, analysis datasets and this protocol are public in this repository. Source full texts are not redistributed, for copyright reasons.

## 12. Amendments

None at deposit. Future changes will be listed in `docs/DEVIATIONS.md` with date, reason and whether results had been seen.

## References (protocol)

- Basu S, Aggarwal A, Dushyant K, Garg S. Occupational noise induced hearing loss in India: a systematic review and meta-analysis. *Indian J Community Med* 2022;47(2):166–171. doi:10.4103/ijcm.ijcm_1267_21.
- Government of Tamil Nadu. Tamil Nadu Occupational Safety, Health and Working Conditions Rules, 2022. Gazette Extraordinary No. 216, 11 April 2022, Schedule XXVIII.
- ISO 1999:2013. Acoustics: estimation of noise-induced hearing loss. Geneva: International Organization for Standardization.
- Burns W, Robinson DW. *Hearing and Noise in Industry*. London: HMSO; 1970.
