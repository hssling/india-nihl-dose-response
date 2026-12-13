# Occupational noise and hearing loss among Indian workers: protocol and extraction dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25159074.svg)](https://doi.org/10.5281/zenodo.25159074)

**Cite the protocol deposit as:** Siddalingaiah HS, Balakrishna S. Occupational noise level, exposure duration and hearing loss among Indian workers: protocol and verified extraction dataset for a systematic review and Bayesian dose-response meta-analysis (v0.1.1-protocol). Zenodo; 2026. doi:10.5281/zenodo.25159074

Protocol, search records and verified data-extraction sheet for a systematic review and Bayesian dose–response
meta-analysis of occupational noise-induced hearing loss in India.

**Authors:** Siddalingaiah H S (Community Medicine) and Savitha Balakrishna (Otorhinolaryngology), Shridevi Institute of
Medical Sciences and Research Hospital, Tumakuru, India.

## Status: please read

Release `v0.1.1-protocol` (archived on Zenodo) is a **time-stamped public deposit of the analysis plan**. It has the same protocol and data as `v0.1.0-protocol` (13 December 2026), which Zenodo failed to archive; v0.1.1 adds only Zenodo metadata (`.zenodo.json`). It is **not** a formal registry
entry (PROSPERO, OSF Registries).
- **What came before the deposit:** searching, screening and data extraction were completed before the protocol was
  written. That is why PROSPERO could not be used.
- **What had not been computed:** no pooled estimate, model or curve had been computed when the protocol was
  deposited.
- **Changes:** any later change is logged in [`docs/DEVIATIONS.md`](docs/DEVIATIONS.md).

Full details are in section 0 of [`PROTOCOL_v1.md`](PROTOCOL_v1.md).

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
