# Data dictionary and provenance

All `variant` fields are ordered five-residue antibody CDR-L1 identifiers. The same identifier joins training, evaluation, and prediction datasets; the cohorts are not interchangeable, and not every training variant is necessarily in the enumerated library. A binding label and a measured affinity are different types of evidence.

## Training datasets

| File | Fields and interpretation |
| --- | --- |
| [classification_training.json](classification_training.json) | 505 rows in original training order. `cov1_binding` and `cov2_binding` are processed labels (1 = positive, 0 = negative under the study's label rules). `cov2_label_basis` records `measured_kd`, `response_only`, or `no_positive_evidence`. |
| [affinity_training.json](affinity_training.json) | 228 rows in original training order. `actual_kd_um` is measured CoV-2 K_D (µM). This file does not contain imputed values, CoV-1 K_D, or values assigned to nonbinders. |

Classification uses the immobilization-above-350-RU cohort. CoV-1 labels originate from the maximum-immobilization source row for each variant under the historical label policy. CoV-2 response-only positives have SPR evidence from wells excluded from the affinity fit; no K_D was imputed for them. A zero classification label is not a quantitative affinity value.

## Held-out evaluation

| File | Fields and interpretation |
| --- | --- |
| [classification_oof.json](classification_oof.json) | 5,050 rows: 505 held-out predictions per target and family. `target` is `Co1_binding` or `Co2_binding`; `actual` is the processed label; `oof_probability` is the positive-class prediction; `threshold_train_oof` and `oof_decision` record the train-side cutoff and resulting held-out binary decision. |
| [affinity_oof.json](affinity_oof.json) | 1,140 rows: each of 228 variants once per `repeat`; `outer_fold` is the held-out fold within that repeat. `predicted_log10_kd_um` is on the log10 scale. Join on `variant` for measured values. |
| [evaluation_metrics.json](evaluation_metrics.json) | Pooled classification metrics per target and family (with selected fold means and SDs), and pooled affinity metrics after averaging repeated held-out log predictions per variant. |

These are held-out predictions, not predictions from the all-data fitted models in the archive.

## Model artifacts

The [model catalog](model_catalog.json) gives exact input order, settings, thresholds, and fitted-state summaries. [fitted_models.zip](fitted_models.zip) contains the ten original classifiers and one RBF-SVR. For usage and the joblib safety note, see the [model guide](../MODEL_CARD.md#using-the-saved-models).

## Library predictions

[selection.sqlite3](selection.sqlite3) is a derived reference snapshot: 72,000 library variants and the complete 2,106-variant eligible ranking.

| Table / field | Meaning |
| --- | --- |
| `library_predictions.variant` | Unique library identifier |
| `library_predictions.co1_*`, `co2_*` | Thresholded library predictions for each target and family (0 = predicted non-binding, 1 = predicted binding) |
| `library_predictions.stored_selectivity_votes` | Number of families with a CoV-2 binding call and CoV-1 non-binding call |
| `library_predictions.predicted_log10_kd_um` | CoV-2 affinity prediction in log10(K_D in µM), not a measurement |
| `reference_ranking.rank`, `variant` | One-based rank and linked variant identifier within the eligible pool |

```sh
sqlite3 -readonly data/selection.sqlite3 '.schema'
sqlite3 -readonly -header data/selection.sqlite3 'SELECT stored_selectivity_votes AS votes, count(*) AS n FROM library_predictions GROUP BY votes;'
```

## Sources

The [publication manifest](publication_manifest.json) records input export paths relative to the original analysis and checksums for the new release files. Classification labels and OOF data come from the `immob_gt350` response-positive-policy cohort. Affinity evaluation uses the `updated_filtered` records; measured values come from the `training_updated` cohort in `immobilization_filter_tables.json`. The [ranking manifest](manifest.json) records the original prediction exports and checksums. Source paths are provided for provenance; the underlying experiment files are not bundled.
