# Extractor brief — G2P meta-analysis data extraction

You extract quantitative data for a PRISMA systematic review + three-level meta-analysis.
Effect size (computed later by code): Δ = atanh(r_method) − atanh(r_baseline), within the same study, dataset, trait and validation split.

## Inputs
- Per-paper reading card already written: `Review_Workspace/notes/<BATCH>_cards.md` — READ THE CARD FIRST (it says where results live, what the baseline is, risks).
- Text: `Review_Workspace/text/P###.txt` (full text incl. tables; page markers `=== PAGE n ===`).
- To save effort: read Methods (data, CV, tuning) and Results + ALL TABLES carefully; skim Intro/Discussion only if needed.
- PDF tables are flattened in the text; reconstruct columns carefully. Check that values make sense (correlations in −1..1; baseline row matches text statements). If you cannot reconstruct a table reliably, say so in `note`.

## Output A — `Review_Workspace/extraction/<BATCH>_effects.csv`
One row per **paper × dataset × trait × (environment if separate) × validation scheme × method**, where the method AND a baseline were evaluated on the SAME data split.
- Extract **ALL methods** reported (not only the best one) — this avoids selection bias. Include the baseline's own row? NO — baseline values go in `baseline_r` columns of each method row.
- Baseline priority: GBLUP > rrBLUP/RR-BLUP/ridge-BLUP (equivalent) > BRR/BayesC-with-ridge > BayesB > BLASSO > other linear. Record which in `baseline_name`. If GBLUP and rrBLUP both exist, baseline = GBLUP and rrBLUP becomes a method row.
- If a study has many environments per trait, extract per environment only if a table gives them AND total rows stay ≤ ~250 for the paper; otherwise use the across-environment mean per trait (state in `note`).
- If many CV schemes (CV1/CV2/CV0...), extract each scheme as separate rows.
- If values are ONLY in figures: do NOT guess — write ONE row with `value_source=figure_only`, method/baseline names, null r values, figure number in `note`. Same for `supplement_only`.
- Classification/AUC/kappa/MSE-only papers: extract the reported metric in `metric` with values in the r columns ONLY if the metric is a correlation (pearson, spearman, accuracy r/√h²). For MSE/NRMSE/AUC/kappa-only, write the values in `other_metric_baseline` / `other_metric_method` and leave r columns null.

Columns (exact header, comma-separated, quote text fields):
```
pid,dataset_id,species,group,population_type,trait,trait_category,environment,h2,n_total,n_train,n_test,k_folds,cv_reps,n_markers,marker_platform,cv_scheme,cv_detail,baseline_name,baseline_r,baseline_se,method_name,method_family,method_subfamily,method_r,method_se,metric,other_metric_name,other_metric_baseline,other_metric_method,extra_inputs,extra_inputs_in_baseline,tuning_method,tuning_baseline,value_source,page,note
```
Coding rules:
- `dataset_id`: short stable name; reuse well-known names so shared datasets can be clustered: `wheat599_CIMMYT`, `maize_G2F`, `SoyNAM`, `rice_RDP1`, `rice_3K`, `QTLMAS2010`, `QTLMAS2012`, `QTLMAS_XVI`, `PIC_pig`, `German_Holstein_Zhang`, `EYT_CIMMYT_<yr>`, etc. Otherwise `<Author><Year>_<short>`.
- `group`: crop | tree | forage | livestock | poultry | aquaculture | simulated
- `population_type`: inbred_lines | hybrids | diversity_panel | breeding_population | biparental/NAM | clonal | purebred | crossbred | multi-breed | simulated | other
- `trait_category`: yield | quality | disease | abiotic_stress | phenology | morphology | production | reproduction | health | carcass_meat | feed_efficiency | behaviour | other
- `cv_scheme`: random_kfold | random_holdout | LOO | CV1 | CV2 | CV0 | CV00 | forward_time | across_population | cluster_structured | independent_validation | other
- `method_family`: LMM/K (GBLUP variants, rrBLUP, ssGBLUP, RKHS, Gaussian/arc-cosine kernels, EGBLUP, ADE-GBLUP) | Bayes (BayesA/B/C/Cπ/R, BL, BRR) | ML (SVR/SVM, KRR, RF, GBM/XGBoost/LightGBM, KNN, PLS, LASSO/EN, stacking, ensembles) | DL (MLP/DNN, CNN, LCNN, RNN/LSTM, transformer, GNN, autoencoder, hybrid DL+GBLUP) | INT (any method whose gain comes from EXTRA INPUTS the baseline lacks: G×E, env covariates, omics, phenomics, pedigree/single-step, multi-trait).
- `method_subfamily`: free short label: GBLUP, rrBLUP, ssGBLUP, RKHS_Gaussian, arc_cosine, EGBLUP_epistasis, ADE_GBLUP, BayesA, BayesB, BayesC, BayesCpi, BayesR, BL, BRR, SVR, KRR, RF, GBM, XGBoost, LightGBM, KNN, PLS, LASSO, EN, stacking, ensemble, MLP, CNN, LCNN, LSTM, transformer, GNN, autoencoder, hybrid_DL_GBLUP, MT_GBLUP, GxE_kernel, ...
- `extra_inputs`: none | env | omics | phenomic | pedigree | multitrait | GxE | combos with `+`. `extra_inputs_in_baseline`: same coding for the baseline.
- `tuning_method`: e.g. `grid_inner_cv`, `bayesopt_inner_cv`, `default`, `REML`, `MCMC_default_priors`, `tuned_on_test`, `unclear`. Same for `tuning_baseline`.
- `metric`: pearson | spearman | accuracy_r_over_sqrt_h2 | other
- `value_source`: table | text | figure_only | supplement_only
- numeric fields: plain numbers, empty if NR. `n_test` = size of ONE test fold/set (e.g. n_total/k for k-fold).

## Output B — `Review_Workspace/extraction/<BATCH>_studies.csv`
One row per paper (all 8 papers, even those with no effect rows). Header:
```
pid,first_author,year,journal,doi,country_first_affil,species,group,paper_type,eligible_meta,ineligible_reason,n_effect_rows,values_location,baseline_included,tuning_symmetry,leakage_risk,leakage_type,validation_design,independent_test,reports_n,reports_markers,reports_h2,reports_sd_se,open_data,open_code,notes
```
- `paper_type`: method_proposal | benchmark | application | review | software | simulation_only | resource
- `eligible_meta`: yes | no (no = review, simulation-only, no genome-wide markers, no baseline, no paired comparison, phenotyping-only)
- `values_location`: tables | text | figures_only | supplement_only | mixed
- `baseline_included`: GBLUP | rrBLUP | other_linear | Bayes_only | none
- `tuning_symmetry`: symmetric | asymmetric_favours_new | asymmetric_favours_baseline | unclear | not_applicable
- `leakage_risk`: low | medium | high | unclear ; `leakage_type`: e.g. `gwas_selection_full_data; tuning_on_test; pca_full_data; target_ebv; relatives_across_folds; none`
- `validation_design`: random_cv | structured_cv | forward | independent | mixed
- yes/no fields: yes | no | partial | on_request

## Writing the files
Write the CSVs with Python (csv module, UTF-8) so quoting is correct. Append paper by paper (save after each paper) so partial progress survives interruptions. Never invent a number. When unsure, leave null and explain in `note`.

Return only: rows written per paper, and any paper you could not extract (with reason). Keep it under 10 lines.
