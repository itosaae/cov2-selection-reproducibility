# Held-out model evaluation

Within each analysis cohort, connected components of five-residue sequences differing at most at one position per edge were kept together in outer folds. For classification, 505 sequences formed 423 components. StratifiedGroupKFold used seed 20260821 separately per antigen. Regression used shuffled GroupKFold with seed 20260821 for one five-fold split per cohort. Inner folds were ungrouped. Grouped outer folds were chosen to keep single-substitution neighbours together.

| File | Contents |
| --- | --- |
| [classification_oof.json](classification_oof.json) | 5,050 held-out predictions: 505 variants per target and model family. `actual` is the processed label; `oof_probability` is the positive-class probability; `threshold_train_oof` and `oof_decision` record the train-side cutoff and binary call. |
| [affinity_oof.json](affinity_oof.json) | 228 rows, one held-out prediction per variant, with `repeat`, `outer_fold`, and predicted log10(K_D in µM). Join on `variant` to [measured K_D](../02-qc-datasets/affinity_training.json). |
| [evaluation_metrics.json](evaluation_metrics.json) | Pooled classification metrics by antigen and model family, selected fold means and SDs, and regression metrics calculated from individual held-out log predictions. |

See the [evaluation methods](../04-fitted-models/MODEL_CARD.md#how-evaluation-is-recorded). These data are not prospective experimental validation outcomes.

## Standardized affinity regression

The 228 sequences include 219 shared with classification and nine with accepted affinity estimates whose immobilization levels fell below the classification cutoff. The latter had maximum immobilization levels of 248.5–344.8 RU. All eleven regression conditions use the same 203 groups and outer folds. Each training split fitted its own scaler. See the [methods and figure captions](encoding-comparison-methods.md).

The table pools one held-out prediction per sequence. RMSE and MAE are on the log₁₀(Kᴅ/µM) scale. The last column counts predictions within twofold of the measured value. The first five rows compare one-hot regressors. The Ridge and RBF-SVR rows also form the [encoding comparison](encoding-comparison.md).

| Encoding | Regressor | RMSE | MAE | Spearman ρ | Within twofold |
| --- | --- | ---: | ---: | ---: | ---: |
| One-hot | RBF-SVR | 0.458 | 0.284 | 0.643 | 158/228 |
| One-hot | Ridge | 0.474 | 0.311 | 0.562 | 147/228 |
| One-hot | Elastic Net | 0.504 | 0.345 | 0.439 | 129/228 |
| One-hot | Extra Trees | 0.524 | 0.354 | 0.445 | 118/228 |
| One-hot | Histogram Gradient Boosting | 0.500 | 0.337 | 0.505 | 130/228 |
| BLOSUM62 | RBF-SVR | 0.471 | 0.296 | 0.615 | 149/228 |
| BLOSUM62 | Ridge | 0.475 | 0.307 | 0.578 | 146/228 |
| IgT5 | RBF-SVR | 0.464 | 0.290 | 0.641 | 159/228 |
| IgT5 | Ridge | 0.484 | 0.311 | 0.623 | 146/228 |
| ESM-2 8M | RBF-SVR | 0.476 | 0.299 | 0.601 | 153/228 |
| ESM-2 8M | Ridge | 0.484 | 0.308 | 0.580 | 145/228 |

[Figure 6](Fig6.pdf) shows mean performance and sample SD across outer folds. For example, the full-size one-hot RBF-SVR mean fold RMSE is 0.428 ± 0.190. The pooled RMSE of 0.458 weights each individual squared prediction error equally.

- [Model comparison](CoVFab_affinity_model_comparison.pdf) and [RBF-SVR parity plots](CoVFab_affinity_RBF_SVR_parity.pdf)
- [All regression learning curves](CoVFab_affinity_learning_curves.pdf), [fold scores](learning-rows.csv) and [summary](learning.csv)
- [Permutation and omission of VL31–VL35](CoVFab_affinity_position_contributions.pdf)
- [Reproduction archive](CoVFab_encoding_comparison.zip) with raw feature matrices, per-fold settings, predictions, position contributions, recorded grids and scripts
