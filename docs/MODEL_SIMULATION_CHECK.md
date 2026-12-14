# Model check on simulated outcomes (14 December 2026)

Before any real outcome was modelled, `src/11_dose_response_model.py` was run in its default **simulated** mode:
- **Structure:** the real study structure from the analysis sets (studies, groups, n, noise levels, years, definitions) was kept.
- **Cases:** case counts were drawn from known parameters: μ = −0.3, τ = 0.8, slope b = 0.08 per dB (0.06 per year), and definition effects 0.4 and 0.2.
- **Fitting:** NUTS with 4 chains × 1,500 draws after 1,500 warm-up draws.

| Model | True slope | Estimate (95% CrI) | Max R-hat | Min bulk ESS |
|---|---|---|---|---|
| Primary (noise, 53 rows / 18 studies) | 0.080 | 0.082 (0.067–0.099) | 1.002 | 1,030 |
| Split, within-study | 0.080 | 0.078 (0.061–0.096) | 1.001 | 1,311 |
| Split, between-study | 0.080 | 0.114 (0.064–0.162) | 1.001 | 1,311 |
| Years (52 rows / 8 studies) | 0.060 | 0.059 (0.048–0.071) | 1.001 | 1,702 |
| Noise immission level | 0.080 | 0.091 (0.059–0.125) | 1.001 | 2,804 |
| Random slopes (SA11) | 0.080 | 0.092 (0.064–0.126) | 1.008 | 535 |
| Noise as a range, latent (SA6) | 0.080 | 0.081 (0.061–0.103) | 1.001 | 1,062 |

**Every true value lies inside its 95% credible interval.** All runs meet the protocol's convergence rule (R-hat < 1.01, bulk ESS > 400).

**The between-study slope is the least precise.** It rests on 18 study means against 53 rows within studies. This is why the protocol identifies the dose–response mainly from gradients within studies.

**No real outcome has been modelled.**
