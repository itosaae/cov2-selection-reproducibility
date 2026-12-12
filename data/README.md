# Data dictionary and provenance

`selection.sqlite3` is a read-only reference snapshot of derived predictions. It contains ordered five-residue antibody CDR-L1 segments, not nucleocapsid sequences or full antibody sequences.

| Table / field | Meaning |
| --- | --- |
| `library_predictions.variant` | Unique library identifier: five ordered amino-acid letters |
| `library_predictions.co1_*`, `co2_*` | Original thresholded decisions (0 = predicted non-binding, 1 = predicted binding) |
| `library_predictions.stored_selectivity_votes` | Number of families with CoV-2 decision = 1 and CoV-1 decision = 0 |
| `library_predictions.predicted_log10_kd_um` | Frozen CoV-2 prediction, log10(K_D in µM), not a measurement |
| `reference_ranking.rank` | One-based rank within the 2,106 eligible variants |
| `reference_ranking.variant` | Identifier linking to the 72,000-row prediction snapshot |
| `affinity_training.json`: `variant` | Five-residue identifier in the original affinity training row order |
| `affinity_training.json`: `actual_kd_um` | Positive measured CoV-2 K_D in µM, not a model prediction |

The five classifiers were additive logistic regression, pairwise logistic regression, Extra Trees, XGBoost, and RBF-SVM. Classification used 505 variants; decision thresholds were medians of training-side MCC thresholds from nested cross-validation. The affinity refit uses positional one-hot input without rescaling and RBF-SVR (C=10, epsilon=0.1, gamma=0.01), using 228 measured records with no pseudo-K_D values.

Frozen predictions came from `diversity_library_classification_plus_regression_72000.csv`. The reference checks use `co2_selective_all_2106_ranked_actual_kd_only.csv` and the original top-211 export. The measured labels are the five-residue identifier and measured K_D only, from `training_updated` in `immobilization_filter_tables.json`. Digests are in [manifest.json](manifest.json).
