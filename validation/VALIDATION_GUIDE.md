# Double-extraction guide (two independent extractors)

**Why:** the proposal (§6.3) promises that two people extract 20% of papers independently, so agreement can be reported.
Reviewers will check this. Here the AI extraction is the first pass. Two humans re-extract a random 20% blind, and their
agreement with each other and with the AI shows that the whole data set can be trusted.

## What is in this folder
| File | Who uses it |
|---|---|
| `sample_list.csv` | 38 studies (20% of 192), stratified by plant/animal × method-paper/benchmark, random seed 2026 |
| `Extractor_A.xlsx`, `Extractor_B.xlsx` | identical blank workbooks: one per person |
| `VALIDATION_GUIDE.md` | this guide |
| `_ai_reference.csv` | AI values. **Do not open it until both workbooks are finished.** |
| `compute_agreement.py` | computes agreement afterwards |

Do not re-run `make_validation_package.py`: the sample is frozen.

## Roles
- **Extractor A** and **Extractor B**: the two co-authors. Each works alone, with no discussion until both are finished.
- **Arbiter**: a third person (e.g. the supervisor) who resolves disagreements.

## Step by step (each extractor)
1. Copy your workbook and rename it, e.g. `Extractor_A_MH.xlsx` (your initials).
2. Open the PDF for each study listed in sheet `studies` (`pdf_file` column; the PDFs are in the `PDFs/` folder).
3. **Sheet `effects`:** each row is one comparison. The blue key columns tell you which one: dataset, trait, environment,
   CV scheme, method, baseline. Fill the yellow columns from the paper:
   - `baseline_r`, `method_r`: the accuracy exactly as printed (2–3 decimals). Use the paper's own metric and choose it in
     `metric` (pearson / spearman / accuracy_r_over_sqrt_h2 / other).
   - `n_train`, `n_test` (size of ONE test fold or set), `n_markers` (after QC), `h2` (if reported).
   - `value_source_page`: where you found it, e.g. "Table 3, p7" or "Fig 2b, p6, bar label".
   - If the comparison is not in the paper, or you cannot find the value, write `NR` and explain in `comment`.
4. **Sheet `missed_rows`:** add any comparison of a method vs the baseline on the same split that is in the paper but NOT
   listed (this measures how much the first pass missed). Same columns.
5. **Sheet `studies`:** one row per paper, chosen from the drop-down lists:
   - `tuning_symmetry`: *symmetric* = baseline and new method tuned with similar effort (REML or Bayesian self-tuning counts
     as tuned); *asymmetric_favours_new* = new method grid- or Bayes-optimised but baseline at defaults (or the reverse).
   - `leakage_risk`: *high* if the test data were used for marker/feature selection (GWAS), scaling, PCA, tuning or early
     stopping, or the response is a full-data EBV; *medium* if relatives or repeated records cross folds or this is unclear;
     *low* otherwise.
   - `validation_design`: random_cv / structured_cv (cluster or family-wise) / forward (time) / independent / mixed.
   - `baseline_included`, `independent_test`, `reports_n`, `reports_markers`, `reports_h2`, `reports_sd_se`, `open_data`,
     `open_code`: as named.
6. Expected time: about 15–25 min per paper, roughly 10–15 h per person in total.

## After both are finished
```powershell
python validation/compute_agreement.py validation/Extractor_A_XX.xlsx validation/Extractor_B_YY.xlsx
```
This writes `validation/results/agreement_summary.md`, `value_discrepancies.csv` and `audit_discrepancies.csv`.
1. A and B meet and resolve every discrepancy against the PDF. If they can't agree, the arbiter decides. Record the
   consensus value.
2. Send me the consensus file. I will correct the AI data set where the consensus differs, re-run the analysis, and report
   the agreement in the paper.

## Target levels (what we report)
- Numeric values: ≥ 95% within ±0.01 and ICC ≥ 0.95 between extractors.
- Audit items: Cohen's κ ≥ 0.6 (substantial). Leakage and tuning items are expected to be lower; that is fine, we report
  them honestly and resolve by consensus.
- AI vs consensus: the same thresholds. If the AI error rate is above about 5%, I will re-check the affected papers in the
  whole data set.

## Sentence for the Methods (fill in the numbers later)
> "A random stratified 20% of included studies (n = 38) was re-extracted independently by two reviewers blinded to each
> other and to the first-pass extraction. Agreement was high for accuracy values (ICC = __; __% within ±0.01) and
> moderate-to-substantial for risk-of-bias items (κ = __–__). Discrepancies were resolved by consensus with a third
> reviewer."
