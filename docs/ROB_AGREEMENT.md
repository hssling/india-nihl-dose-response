# Risk-of-bias appraisal: agreement and reconciliation (14 December 2026)

**Reviewers.** Reviewer 1: Siddalingaiah H S (`data_analysis/rob_reviewer1.csv`; every answer other than "Unclear" carries a quote checked against the source). Reviewer 2: Savitha Balakrishna, appraising independently and blind to Reviewer 1 (`rob_packet/NIHL_risk_of_bias_reviewer2_completed.xlsx`). Rules: `docs/ROB_APPRAISAL_GUIDE.md`.

**Agreement before reconciliation** (30 studies, 14 items, 420 judgements; `data_analysis/rob_agreement.txt`): 79% overall, Cohen's κ 0.64. By item, κ ranged from 0.86 (Q6, case definition) and 0.82 (Q3, sample size) to 0.07 (Q5, coverage of the sample). The SA10 high-risk classification agreed for 25 of 30 studies.

**Pattern of disagreement.** 65 of the 90 disagreements were Reviewer 1 "Yes" against Reviewer 2 "Unclear". In nearly all of them Reviewer 1's quote shows the information is in the paper (for example, enrolled and analysed numbers, case counts, exclusion of ear disease), so the difference is how much reporting each reviewer required, not a misread. Q5 (coverage) and Q8 (statistics) account for 29 of the 90.

**Reconciliation** (`src/17_settle_rob.py` → `data_analysis/rob_resolutions.csv` → `rob_final.csv`). Each disagreement was settled against the source text and the guide. Reviewer 2 reviewed Reviewer 1's appraisal and agreed with it. 84 answers went to Reviewer 1; 6 changed after re-reading:

| Study | Item | Final | Basis |
|---|---|---|---|
| 15 | Q2 | Yes | "randomly selected" (Reviewer 2 correct) |
| 15 | Q8 | Unclear | percentages with n but no case counts |
| 41 | Q2 | Yes | randomly selected mills (Reviewer 2 correct) |
| 42 | Q2 | Yes | whole Pune traffic branch examined, a census (Reviewer 2 correct) |
| 36 | Q1 | Yes | defined occupation (Reviewer 2 correct) |
| 40 | Q5 | Yes | all 247 tested are in the results (Reviewer 2 correct) |

**SA10.** The five studies whose high-risk status differed (15, 23, 24, 41, P38528033) were all settled to Reviewer 1's answers on the noise and audiometry items, each with a quote: study 15 has no test room reported; 23 and 24 report measured area noise and a calibrated audiometer; 41 reports a 14-hour rest; P38528033 a soundproof room. The final high-risk set (16 studies: 4, 05, 08, 10, 14, 15, 22, 25, 27, 28, 36, 42, 43, P39618895, P40029681, P43073918) is identical to the provisional one, so the SA10 fits already run stand: noise slope 0.079 per dB (0.063 to 0.095), 90 vs 85 dB(A) excess 9.3 points (6.8 to 11.4); years slope 0.117; pooled prevalence 43.9% (29.2 to 60.0).
