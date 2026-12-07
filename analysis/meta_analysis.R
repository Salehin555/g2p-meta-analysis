# meta_analysis.R — reference implementation with metafor + clubSandwich (Viechtbauer 2010; Pustejovsky & Tipton 2018)
# Reproduces the main models of analysis/02_meta_analysis.py so the Python results can be verified.
# Usage:  Rscript analysis/meta_analysis.R      (run from Review_Workspace/)
# Needs:  install.packages(c("metafor", "clubSandwich", "dplyr", "readr"))

suppressPackageStartupMessages({library(metafor); library(clubSandwich); library(dplyr); library(readr)})
dir.create("analysis/results_R", showWarnings = FALSE)
M <- read_csv("analysis/data/effects_meta.csv", show_col_types = FALSE)
fam_order <- c("Additive LMM variant", "Kernel/non-additive LMM", "Bayesian", "Classical ML", "Deep learning")
meth <- M %>% filter(!extra_info_contrast, family2 %in% fam_order)

fit3 <- function(d, mods = ~ 1) {
  rma.mv(yi, vi, mods = mods, random = ~ 1 | pid / dataset_key, data = d, method = "REML", sparse = TRUE)
}
robust <- function(fit, d) coef_test(fit, vcov = "CR2", cluster = d$pid)   # CR2 + Satterthwaite df

# ---- RQ2: pooled effect per family (intercept-only three-level model)
rq2 <- lapply(c(fam_order, "All ML + DL"), function(f) {
  d <- if (f == "All ML + DL") filter(meth, family2 %in% c("Classical ML", "Deep learning")) else filter(meth, family2 == f)
  if (n_distinct(d$pid) < 3) return(NULL)
  m <- fit3(d); r <- robust(m, d); p <- predict(m)
  data.frame(family = f, k = m$k, studies = n_distinct(d$pid), est = m$b[1],
             se_CR2 = r$SE[1], df_satt = r$df_Satt[1], p_CR2 = r$p_Satt[1],
             ci_lb = m$b[1] - qt(.975, r$df_Satt[1]) * r$SE[1], ci_ub = m$b[1] + qt(.975, r$df_Satt[1]) * r$SE[1],
             pi_lb = p$pi.lb, pi_ub = p$pi.ub, sigma2_study = m$sigma2[1], sigma2_dataset = m$sigma2[2])
})
rq2 <- bind_rows(rq2); write_csv(rq2, "analysis/results_R/RQ2_pooled_by_family_metafor.csv"); print(rq2)

# ---- family moderator model + robust Wald test of equal effects
mm <- fit3(meth, ~ 0 + family2)
print(Wald_test(mm, constraints = constrain_equal(1:length(coef(mm))), vcov = "CR2", cluster = meth$pid))

# ---- RQ3: multivariable meta-regression for ML + DL
nl <- meth %>% filter(family2 %in% c("Classical ML", "Deep learning")) %>%
  mutate(log_ntrain_c = log_ntrain - 3, structured_cv = as.numeric(cv_class == "structured/forward"),
         tuning_asym_new = as.numeric(tuning_symmetry == "asymmetric_favours_new"),
         leak_high = as.numeric(leakage_risk == "high"),
         animal = as.numeric(tolower(group) %in% c("livestock", "poultry", "aquaculture")),
         dl = as.numeric(family2 == "Deep learning")) %>% filter(!is.na(log_ntrain_c))
mv <- fit3(nl, ~ log_ntrain_c + structured_cv + tuning_asym_new + leak_high + animal + dl)
print(robust(mv, nl))

# ---- reporting bias: multilevel Egger (SE as moderator)
for (f in fam_order) {
  d <- filter(meth, family2 == f); if (n_distinct(d$pid) < 5) next
  e <- fit3(d, ~ sqrt(vi)); cat(f, ": Egger slope ", round(coef(e)[2], 3), ", CR2 p = ", round(robust(e, d)$p_Satt[2], 3), "\n")
}
