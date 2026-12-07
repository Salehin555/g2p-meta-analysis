# G2P meta-analysis: statistical and machine learning methods for genotype-to-phenotype prediction

Data and code for the systematic review and three-level meta-analysis
*"Statistical and machine learning methods for genotype-to-phenotype prediction: a systematic review and meta-analysis"*.

The review pools 11,201 paired accuracy estimates from 158 studies (192 included in the review) and compares each
prediction method with GBLUP on the same data split, using Δz = atanh(r_method) − atanh(r_GBLUP).

## Repository layout
| Path | Content |
|---|---|
| `PAPER_INDEX.csv` | The 192 included studies (ID P001–P192, author, title, DOI) |
| `extraction/B*_effects.csv` | Main extraction: one row per study × dataset × trait × validation scheme × method |
| `extraction/R*_effects.csv` | Values recovered from figure labels, digitized figures and open supplements, and re-extraction of published versions |
| `extraction/*_studies.csv` | Study-level sheet: eligibility, audit items (tuning symmetry, leakage risk, validation design, reporting, openness) |
| `extraction/_EXTRACTOR_BRIEF.md`, `_RECOVERY_BRIEF.md` | Extraction codebook and rules |
| `data_online/` | Crossref and OpenAlex metadata for all DOIs (journal, year, journal impact) |
| `analysis/` | Analysis pipeline (Python) and the metafor/clubSandwich cross-check (R) |
| `analysis/results/` | All result tables (pooled effects, moderators, sensitivity, reporting bias, certainty) |
| `analysis/figures/` | All manuscript figures (PDF and 300 dpi PNG) |
| `validation/` | Double-extraction package for the 20% validation sample and the agreement script |
| `tools/` | Scripts that download the Crossref and OpenAlex metadata |

## Reproduce the analysis
Requirements: Python ≥ 3.10 (`pip install -r requirements.txt`) and, for the cross-check, R ≥ 4.3 with
`metafor`, `clubSandwich`, `dplyr` and `readr`. Figures use the Times New Roman font.

```bash
python analysis/01_build_dataset.py      # merge extraction sheets, compute effect sizes -> analysis/data/
python analysis/02_meta_analysis.py      # RQ2, RQ3, RQ5, sensitivity, reporting bias, certainty (~15 min)
python analysis/03_figures.py            # Figs 4-8, S1-S2
python analysis/04_prisma.py             # Fig 3 (PRISMA 2020)
python analysis/05_schematics.py         # Figs 1, 2, 9
python analysis/06_extra_moderators.py   # paper type as moderator
python analysis/07_graphical_abstract.py  # graphical abstract (vector icons from icons.py)
python analysis/test_metalib.py          # simulation check of the meta-analysis engine
Rscript analysis/meta_analysis.R         # metafor + clubSandwich (CR2) cross-check
```

## Methods in brief
- **Effect size:** Δz = atanh(r_method) − atanh(r_baseline) on the same split. Sampling variance 2(1 − ρ)/(n_test − 3) with ρ = 0.8, plus sensitivity analyses at ρ = 0.5 and 0.9.
- **Model:** three-level random effects, with estimates nested in dataset-traits nested in studies, fitted by REML.
- **Inference:** cluster-robust confidence intervals (CR2 in R, CR1 in Python) and 95% prediction intervals.
- **Moderators:** univariable and multivariable meta-regression.
- **Reporting bias:** multilevel Egger-type test and contour-enhanced funnel plots.
- **Certainty:** GRADE-adapted ratings.
- **Quality-control rules:** de-duplication of recovered rows, and exclusion of failed baseline fits. Both rules are documented in `analysis/01_build_dataset.py`.

## Notes
- Source PDFs and full texts are not included for copyright reasons; every study can be retrieved from its DOI.
- Values recovered from figures are coded `figure_labels` or `figure_digitized` in `value_source`. The sensitivity analyses report results with and without them.

## License
Code: MIT License (see `LICENSE`). Extracted data and results: CC BY 4.0.
