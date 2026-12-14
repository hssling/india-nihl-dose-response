# Risk-of-bias appraisal: items and decision rules

Protocol section 6: the JBI critical-appraisal checklist for studies reporting prevalence data (Munn et al., Int J Evid Based Healthc 2015;13:147–53) plus three items specific to noise-induced hearing loss. Both reviewers appraise every included primary study (30 studies) independently. The four studies known only through the 2022 review (29–32) cannot be appraised and are marked "not appraisable".

These rules were written on 14 December 2026, before any appraisal was made. They turn each item into a decision that two reviewers can apply the same way.

**Answers:**
- **JBI items:** Yes / No / Unclear / Not applicable.
- **"Unclear":** use it when the paper does not report what the item needs.
- **Abstract-only studies (4, 36, 43):** answer from the abstract alone.

## JBI items

| Item | Question | Yes if … | No if … |
|---|---|---|---|
| Q1 | Was the sample frame appropriate to address the target population? | The frame is the workforce of a defined workplace, occupation or industry (for example, all workers of named units). | The frame is people who would differ systematically from the occupational group (for example, volunteers from a camp). |
| Q2 | Were study participants sampled in an appropriate way? | A census of all eligible workers, or a random or systematic sample. | Convenience or volunteer sampling. |
| Q3 | Was the sample size adequate? | A sample-size calculation is reported and was met. | A calculation is reported and was not met. |
| Q4 | Were the study subjects and the setting described in detail? | Workplace or industry, and at least age and years of exposure (or job) of participants, are described. | Neither the setting nor the participants are described. |
| Q5 | Was the data analysis conducted with sufficient coverage of the identified sample? | Results cover at least 90% of the participants enrolled, or missing participants are accounted for. | More than 10% of enrolled participants are missing from the results without explanation. |
| Q6 | Were valid methods used for the identification of the condition? | Pure-tone audiometry, with the frequencies and the dB threshold of the case definition stated. | No audiometry (self-report, screening questionnaire), or a non-standard method (for example, BERA alone). |
| Q7 | Was the condition measured in a standard, reliable way for all participants? | The same audiometric procedure was used for all participants (stated equipment or examiner and procedure). | Different procedures for different participants. |
| Q8 | Was there appropriate statistical analysis? | Prevalence is given with its numerator and denominator (case counts and n). | Percentages only, with no denominator. |
| Q9 | Was the response rate adequate, and if not, was low response managed appropriately? | Participation was at least 80% of those invited, or non-response is described and addressed. | Participation below 80% without any handling. |

**Answering "Unclear":** for every item, answer Unclear when the paper does not give the information the item needs. In particular:
- **Q3:** Unclear when no calculation is reported.
- **Q4:** Unclear when only partial description is given.
- **Q5:** Unclear when enrolled and analysed numbers cannot be compared.
- **Q6:** Unclear when audiometry was done but the frequencies or threshold are not stated.
- **Q7:** Unclear when the procedure is not described.
- **Q9:** Unclear when participation is not reported.

## Noise-specific items

| Item | Question | Answers |
|---|---|---|
| N1 | How was noise exposure measured? | **Dosimetry or 8-h LAeq** (personal dosimeter, or an 8-hour equivalent level) / **Sound level meter spot readings** (area or machine readings, including Leq over short periods) / **Not measured or not reported** (a level cited from other sources, or "exposed to >85 dB" without a measurement) |
| N2a | Was audiometry done in a sound-treated booth or a stated quiet room? | Yes / No / Unclear |
| N2b | Was audiometer calibration reported? | Yes / No / Unclear |
| N2c | Was noise rest of at least 14 hours before audiometry stated? | **Yes:** 14 hours or more. **No:** a shorter rest is stated, or tests were done during or straight after the shift. **Unclear:** not reported. |
| N3 | Were other causes of hearing loss excluded? | **Yes:** ear disease, ototoxic drugs, head injury or conductive loss were excluded by history, examination or air-bone gap. **No:** stated not to be excluded. **Unclear:** not reported. |

## Rule for sensitivity analysis 10

A study is at **high risk of bias on noise measurement or audiometric conditions** if either of these holds:
- N1 is "Not measured or not reported"; or
- none of N2a, N2b and N2c is "Yes".

Sensitivity analysis 10 drops these studies.

**What the rule changes.** It fixes the threshold that protocol section 9 left implicit ("high risk of bias on noise measurement or audiometric conditions"). It was set before any appraisal, and it is logged in `docs/DEVIATIONS.md`.

## Reconciliation

- **Comparison:** the two appraisals are compared item by item. Agreement is reported as the percentage of agreement and Cohen's κ, for each item and overall.
- **Disagreements:** each is settled against the paper's text. The settled answer and the quote supporting it are recorded in `data_analysis/rob_final.csv`.

**Studies that cannot be appraised.** The four studies known only through the 2022 review (29–32) are not in the dose or years sets. In the pooled-prevalence version of SA10 they are dropped, because their risk cannot be shown to be low. This was decided before SA10 was run.
