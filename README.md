# Occupational noise and hearing loss among Indian workers: protocol and extraction dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25196456.svg)](https://doi.org/10.5281/zenodo.25196456)

**Cite the data, code and results accompanying the manuscript (v0.2.1) as:** Siddalingaiah HS, Balakrishna S. Occupational noise level, exposure duration and hearing loss among Indian workers: data, code and results of a systematic review and Bayesian dose-response meta-analysis (v0.2.1). Zenodo; 2026. doi:10.5281/zenodo.25196456

**Cite the pre-analysis data deposit (v0.2.0) as:** Siddalingaiah HS, Balakrishna S. Occupational noise level, exposure duration and hearing loss among Indian workers: protocol, double-checked extraction dataset and analysis code for a systematic review and Bayesian dose-response meta-analysis (v0.2.0). Zenodo; 2026. doi:10.5281/zenodo.25180798

**Cite the protocol deposit as:** Siddalingaiah HS, Balakrishna S. Occupational noise level, exposure duration and hearing loss among Indian workers: protocol and verified extraction dataset for a systematic review and Bayesian dose-response meta-analysis (v0.1.1-protocol). Zenodo; 2026. doi:10.5281/zenodo.25159074

Protocol, search records and verified data-extraction sheet for a systematic review and Bayesian dose–response
meta-analysis of occupational noise-induced hearing loss in India.

**Authors:** Siddalingaiah H S (Community Medicine) and Savitha Balakrishna (Otorhinolaryngology), Shridevi Institute of
Medical Sciences and Research Hospital, Tumakuru, India.

## Status: please read

**Releases:**
- **`v0.1.1-protocol`** (13 December 2026, doi:10.5281/zenodo.25159074) is the time-stamped public deposit of the analysis plan and the first-reviewer extraction sheet (`extraction_master_v1.csv`). It is not a formal registry entry. Searching, screening and extraction were completed before the protocol was written. No pooled estimate, model or curve had been computed.
- **`v0.2.0`** (14 December 2026, doi:10.5281/zenodo.25180798) adds the corrected extraction sheet (`extraction_master_v2.csv`). It also adds the analysis datasets built from it and the analysis code, tested on simulated outcomes only. **No model had been run on the real outcomes at this release.**

- **`v0.2.1`** (14 December 2026, doi:10.5281/zenodo.25196456; concept DOI for all versions 10.5281/zenodo.25159073) is the version that accompanies the submitted manuscript. It adds the real-outcome analysis, results ([`docs/RESULTS_SUMMARY.md`](docs/RESULTS_SUMMARY.md)), the two-reviewer risk-of-bias appraisal and its reconciliation ([`docs/ROB_AGREEMENT.md`](docs/ROB_AGREEMENT.md)), the figures script and the later logged corrections.

**How v2 differs from v1:**
- **Second review:** a second reviewer (SB) independently re-extracted every included primary study in two rounds, and re-screened a sample of exclusions.
- **Final check:** all data rows were then audited automatically and re-read independently.
- **Corrections:** every change from v1 to v2 is written as code in `src/05_apply_review_corrections.py` and logged with its reason in [`docs/DEVIATIONS.md`](docs/DEVIATIONS.md). v1 is never edited.

Protocol details are in section 0 of [`PROTOCOL_v1.md`](PROTOCOL_v1.md).

## Contents

| Path | What it is |
|---|---|
| `PROTOCOL_v1.md` | Question, eligibility, models, sensitivity analyses, second-reviewer plan |
| `data_extraction/extraction_master_v1.csv` | Master sheet: 35 included studies (132 data rows), 19 excluded with reasons |
| `data_extraction/extraction_*_2026-12-13.csv` | The three extraction batches the master is built from |
| `src/02_merge_extraction.py` | Inclusion and exclusion rules, written as code; builds the master sheet |
| `src/01_verify_extraction.py` | Checks every extracted number against the source text (needs the full texts, which are not shipped) |
| `search/` | PubMed, Europe PMC and Crossref records, the search scripts, and the full-text retrieval log |
| `docs/KILLCHECK_2026-12-13.md` | Pre-protocol feasibility note |
| `data_extraction/extraction_master_v2.csv` | Corrected sheet: 34 included studies (147 data rows), 20 excluded (v0.2.0) |
| `src/05_apply_review_corrections.py` | Every v1 → v2 correction, with its reason |
| `src/04_*`, `src/07_*`, `data_extraction/second_review_*.csv` | Second-reviewer comparisons (rounds 1 and 2) |
| `src/08_final_extraction_audit.py`, `data_extraction/final_audit_findings.csv` | Final automated audit and its remaining (accepted) findings |
| `docs/SECOND_REVIEW_AGREEMENT.md`, `docs/FINAL_EXTRACTION_CHECK_FOR_RESOLUTION.md` | Agreement report and the final-check decisions |
| `src/10_build_analysis_sets.py`, `data_analysis/*.csv` | Protocol section-7 analysis sets and definition categories |
| `src/11_dose_response_model.py`, `docs/MODEL_SIMULATION_CHECK.md` | Bayesian models (NumPyro); simulated-outcome recovery check |
| `src/11_*`–`src/14_*`, `src/18_*`, `data_analysis/results/`, `docs/RESULTS_SUMMARY.md` | Real-outcome fits (main, sensitivity, leave-one-out), pooled prevalence and contrasts, frequentist checks, LFK index, results summary |
| `docs/ROB_APPRAISAL_GUIDE.md`, `src/16_*`, `src/17_*`, `data_analysis/rob_*` | Risk-of-bias rules, both reviewers' answers (Reviewer 1 with evidence quotes), the settled disagreements and the final appraisal |
| `src/19_figures.py` | Figures 1–4 (PRISMA flow, noise and years dose–response curves refitted with the reported seed, prevalence forest plot); writes to `manuscript/figures/` |
| `verify.py` | Consistency checks (run on every push) |

**Full texts are not included.** Source articles are not redistributed, for copyright reasons. Each data row
carries a short verbatim evidence quote and the study identifiers needed to find the original.

## Reproduce the checks

```
python verify.py            # standard library only
python verify.py --selftest # confirms a tampered value is caught
```

## Licence

MIT for the code. The protocol and extraction data may be reused with citation (see `CITATION.cff`).
