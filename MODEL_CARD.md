# Models and evaluation

## Inputs and targets

All eleven final pipelines use the same five ordered antibody CDR-L1 residues. Each position is encoded as a separate 20-column one-hot block in the order `ACDEFGHIKLMNPQRSTVWY`, giving 100 features before any pairwise expansion. No embedding or full-length antibody sequence is used in these pipelines.

- **Classification:** two binary targets (CoV-1 and CoV-2), each on the same 505 variants from the cohort with variant-level immobilization greater than 350 RU. There are 249 CoV-1 positives and 241 CoV-2 positives. A CoV-2 positive can reflect either a usable measured K_D or response evidence retained only for classification. See the [label dictionary](training-datasets/README.md).
- **Affinity regression:** 228 variants with positive measured CoV-2 K_D values. The target is log10(K_D in µM). This model was trained on measurable affinity only; it is not a binding classifier and should not be treated as validated on nonbinders.

## What is inside

| Family | Structure | What to inspect |
| --- | --- | --- |
| Additive logistic | L2-regularized logistic regression on one-hot columns | Intercept and nonzero logit coefficients |
| Pairwise logistic | One-hot main effects plus degree-two interaction features; L1-regularized final logistic fit | Fitted main- and pair-term coefficients |
| Extra Trees | Ensemble of 250 randomized classification trees | Trees in the fitted bundle; impurity-based importance summary |
| XGBoost | Ensemble of 250 boosted trees; binary-logistic objective | Booster in the fitted bundle; fitted feature-importance summary |
| RBF-SVM | Radial-basis classifier with probability estimates enabled | Support vectors in fitted bundle; effective gamma in catalog |
| RBF-SVR | Radial-basis regression, C = 10, gamma = 0.01, epsilon = 0.1 | Trained support vectors in fitted bundle; exact settings in catalog |

The [JSON catalog](fitted-models/model_catalog.json) records the estimator classes and full constructor settings, selected parameters, training counts, software-compatible model filenames, and per-classifier decision thresholds. XGBoost uses its default NaN missing-value sentinel, omitted from JSON. Classifier decisions use the rule `P(binding) >= threshold`. The thresholds are the medians of train-side MCC cutoffs from the five outer splits, not a shared 0.5 threshold. Logistic coefficients reflect this feature coding and regularization; they are not causal or experimental mutational effects. Tree importance measures are not comparable to coefficients and do not indicate the direction of an effect.

## How evaluation is recorded

- **Classifiers:** five stratified outer folds, with hyperparameter selection by average precision and MCC-based thresholding conducted on outer training data. Each sequence has one saved held-out prediction per target and family. The merged OOF export retains the threshold used for each row, but not a fold ID. Final all-data settings were selected in a separate five-fold AP search before refitting on all 505 rows; its mean AP in the catalog is not the nested OOF metric.
- **Affinity:** five repeats of five-fold outer CV, with the RBF-SVR parameters tuned on outer training data by minimizing log-scale RMSE. Each variant has one held-out prediction per repeat. Pooled metrics are computed after averaging the five predicted log10(K_D) values for each variant (not by pooling 1,140 repeat rows as independent observations). The final C = 10 pipeline is a separate all-data fit used for the library scores.
- **Interpretation:** held-out predictions evaluate the processed cohorts within this study. Similar CDR-L1 sequences can occur in different random folds. These results do not on their own establish performance on new scaffolds, distinct sequence clusters, or prospective experiments.

The [metrics](held-out-model-evaluation/evaluation_metrics.json) and the [recomputation script](verify_evaluation.py) are provided separately from the models so predictions and observed labels can be inspected without loading an estimator.

## Using the saved models

Install the pinned [Python 3.11 environment](requirements-classification.txt) and extract [fitted_models.zip](fitted-models/fitted_models.zip) to a folder named `fitted_models`. Only deserialize trusted files: joblib is pickle-based and can execute code when loading. To avoid deserialization entirely, inspect the [JSON catalog](fitted-models/model_catalog.json) or run the refit scripts.

```python
import joblib
from pathlib import Path

def inspect_saved_model(model_filename):
    bundle = joblib.load(Path("fitted_models") / model_filename)
    model = bundle["pipeline"].named_steps["model"]
    return type(model).__name__, model.get_params(deep=False)

print(inspect_saved_model("Co2_additive_logistic.joblib"))
print(inspect_saved_model("actual_kd_rbf_svr_final.joblib"))
```

In each archive member, `pipeline` is the fitted scikit-learn pipeline; `best_params` and `training_variants` give the chosen parameters and the reference training order. Classifier bundles additionally record `nested_cv_median_train_only_threshold`. The affinity bundle records the transform and unit of the target.
