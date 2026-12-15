# Held-out model evaluation

Within each analysis cohort, connected components of five-residue sequences differing at most at one position per edge were kept together in outer folds. For classification, 505 sequences formed 423 components. StratifiedGroupKFold used seed 20260821 separately per antigen. Regression used shuffled GroupKFold with seeds 20260821–20260825. Inner folds were ungrouped. Grouped outer folds were chosen to keep single-substitution neighbours together. The ranking was fixed before the planned prospective validation.

| File | Contents |
| --- | --- |
| [classification_oof.json](classification_oof.json) | 5,050 held-out predictions: 505 variants per target and model family. `actual` is the processed label; `oof_probability` is the positive-class probability; `threshold_train_oof` and `oof_decision` record the train-side cutoff and binary call. |
| [affinity_oof.json](affinity_oof.json) | 1,140 rows: one held-out prediction for each of 228 variants in each of five repeats, with `repeat`, `outer_fold`, and predicted log10(K_D in µM). Join on `variant` to [measured K_D](../training-datasets/affinity_training.json). |
| [evaluation_metrics.json](evaluation_metrics.json) | Pooled classification metrics by antigen and model family, selected fold means and SDs, and regression metrics calculated from per-variant mean held-out log predictions. |

See the [evaluation methods](../MODEL_CARD.md#how-evaluation-is-recorded). These data are not prospective experimental validation outcomes.
