# Fitted classification and affinity models

- [Model guide](../MODEL_CARD.md): targets, input encoding, model families, threshold construction, and instructions for opening the models.
- [Model catalog](model_catalog.json): estimator settings, input order, training counts, thresholds, fitted logistic coefficients, and other fitted-state summaries.
- [Original fitted models (ZIP)](fitted_models.zip): ten classifiers and one RBF-SVR. The archive contains joblib files; only deserialize trusted files.

The final all-data models are distinct from the models fitted within [held-out evaluation](../held-out-model-evaluation/).
