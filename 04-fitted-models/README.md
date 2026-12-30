# Fitted classification and affinity models

Start with the [model guide](MODEL_CARD.md) for the input representation, model families, and evaluation design.

| File | What it contains | When to use it |
| --- | --- | --- |
| [model_catalog.json](model_catalog.json) | Input feature order, estimator settings, training counts, classification thresholds, and archive checksums | Inspect the settings used for the final library screen or verify the model files. |
| [fitted_models.zip](fitted_models.zip) | Ten fitted binding classifiers and one fitted RBF-SVR affinity regressor | Load a fitted model for reproduction. Only load joblib files from trusted sources. |

## Reading the catalog

- `feature_order` lists the one-hot input columns. For example, `P1:A` identifies alanine at the first position of the five-residue input.
- `classifiers` contains five model families per antigen. Each entry identifies the target and model, the selected settings, the training counts, and the probability cutoff (`decision_threshold`).
- `affinity_regressor` describes the final CoV-2 RBF-SVR. The fitted pipeline applies StandardScaler to 100 one-hot columns before predicting log10(K_D in µM). It was trained on all 228 measured affinities. The bundle includes the scaler, regressor, alphabet and ordered training IDs.
- `archive_member` and `sha256` identify and verify the corresponding fitted file in the ZIP.

For model performance, open the [held-out evaluation results](../03-model-evaluation/) directly. The catalog's training-side tuning score and the manuscript's held-out metrics describe different stages of evaluation.
