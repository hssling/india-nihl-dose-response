# Occupational noise and hearing loss in India: dose-response meta-analysis — kill check (2026-12-13)

Second author (planned): Dr Savitha Balakrishna (ENT).

## Prior work (novelty)
- Basu, Aggarwal, Dushyant. *Occupational noise induced hearing loss in India: a systematic review and meta-analysis.*
  Indian J Community Med 2022 (PMID 36034244; doi 10.4103/ijcm.ijcm_1267_21). 22 studies, 2010-2019, PubMed/Scopus/DOAJ/Google
  Scholar. Pooled proportion only: NIHL 0.49 (95% CI 0.22-0.76). No exposure level, duration, definition or dose-response
  modelling; heterogeneity unexplained.
- Akbar et al. 2026 (PMID 41564386): coal miners, Asia-Pacific, narrative synthesis (12 studies, few Indian).
- No Indian dose-response (dB(A) x years) synthesis found; no comparison with the ISO 1999 prediction model.

## PubMed search (2026-12-13; search/ folder)
- noise + hearing + India: 139 records; 49 mention measured dB; 39 of those occupational/workplace.
- After excluding non-Indian settings, hearing-test development, equipment-noise-only and non-auditory papers: about 16
  Indian studies report BOTH a measured noise level and a hearing-loss prevalence (several by exposure band, e.g.
  PMID 39559094: 48% at 81-90 dB(A) vs 59% at 91-100 dB(A); PMID 20469757: 34.9% exposed >90 dB vs 7.0% unexposed;
  PMID 36278371: tractor drivers 91.7-97.5 dB(A), 50% vs 10% controls).
- Candidate PMIDs: 15776468 16610545 20469757 21117433 21959115 22718110 23613650 23691834 30442078 36408437 36278371
  39618895 39559140 39559094 38528033 40029681 43073918 42891279 42115875 (dB(C) peak only) 41788516 (non-auditory).

## Verdict: PASS (provisional)
Enough group-level (noise level, prevalence) data points for a dose-response model, pending full-text extraction.
Main risks: (1) hearing-loss definitions differ (PTA 0.5-4 kHz >25 dB vs high-frequency 3-6 kHz vs 4-kHz notch) — model
definition as a covariate; (2) noise reported as ranges, not LAeq,8h means — use midpoints with interval sensitivity;
(3) age and exposure years often only as means; (4) small single-site samples; (5) many full texts behind paywalls
(Springer Indian J Otolaryngol) — some open access (Noise Health, IJOEM, Cureus, BMC, Sci Rep, Ind Health).

## Planned value-add (methods)
- Bayesian dose-response meta-regression of hearing-loss prevalence on LAeq (dB(A)), exposure years and age, with
  definition and sector as covariates, study random effects, and controls where reported.
- Observed-vs-expected: compare each study's prevalence with the ISO 1999:2013 predicted noise-induced permanent
  threshold shift for its LAeq, years and age (excess over the international model = ototoxic co-exposures, no hearing
  protection, informal work).
- Policy: India's Factories Act permissible limit is 90 dB(A) for 8 h; most countries use 85 dB(A). Estimate the
  excess prevalence after 10 and 20 years at 85-90 dB(A) — the exposure band the Indian limit allows but an 85 dB(A)
  limit would not. Verify the current limit under the OSH Code 2020 and its rules before claiming it.
- Wider search still needed: Google Scholar, IndMED, Basu 2022 reference list, Indian occupational-health journals.

## Legal limit (checked 2026-12-13)
- State Factories Rules under the Factories Act 1948 (Karnataka Factories Rules, Schedule 23 to rule 129; third-party
  transcription at comply4hr.com — confirm against the official gazette): permissible exposure 90 dB(A) for 8 h,
  92/6 h, 95/4 h, 97/3 h, 100/2 h ... 115 dB(A) ceiling (5 dB exchange rate); impulse 140 dB peak; "high noise level" =
  90 dB(A) or above; exposure below 90 dB(A) "may be ignored"; hearing conservation programme and pre-employment/annual
  audiometry only where the Table 1 limits are exceeded. So 85-90 dB(A) triggers no protection at all.
- Comparators: US OSHA PEL 90 dB(A) with an 85 dB(A) action level for hearing conservation; NIOSH 85 dB(A) / 3 dB;
  EU Directive 2003/10/EC upper action value 85 dB(A), limit 87 dB(A) (verify citations in the reference audit).
- OSH Code 2020 and its Central Rules: NOT verified - searches did not surface the noise schedule. Must be read from the
  official gazette before the paper states the current limit.
- VERIFIED from an official gazette (2026-12-13): Tamil Nadu Occupational Safety, Health and Working Conditions Rules,
  2022 — Tamil Nadu Government Gazette Extraordinary No. 216, 11 April 2022, Schedule XXVIII "Operations involving High
  Noise and Vibration levels" (rule 81), pp. 123-125 (via prsindia.org). These are state rules made under the OSH Code 2020.
  * "High noise level" = 85 dB(A) or above (scope of the schedule) — lowered from 90 in the old Factories Rules.
  * BUT Table 1 permissible exposure is unchanged: 8 h 90 dBA, 6 h 92, 4 h 95, 3 h 97, 2 h 100, 1.5 h 102, 1 h 105,
    0.75 h 107, 0.5 h 110, 0.25 h 115 (5 dB exchange rate); "Noise exposure of less than 90 dBA may be ignored".
    (Printed inconsistency: Explanation (1) says no exposure above 110 dBA, while the table runs to 115.)
  * Hearing conservation programme and audiometry (within 14 days of employment, then every 12 months; pure tones
    125-8000 Hz) are required only where levels EXCEED the Table 1 limits.
  => Under the new-Code rules, workers at 85-90 dB(A) are "high noise" by definition yet get no audiometry and count as
     compliant. This is the paper's policy hook.
- Central OSH standards under Section 18: status unverified (Ministry FAQ of 13.03.2026 returned HTTP 403). Other
  states' OSH rules not yet checked.
