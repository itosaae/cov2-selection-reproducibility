# Models and evaluation

## Inputs and targets

All eleven final pipelines use the same five ordered antibody CDR-L1 residues. Each position is encoded as a separate 20-column one-hot block in the order `ACDEFGHIKLMNPQRSTVWY`, giving 100 features before any pairwise expansion. No embedding or full-length antibody sequence is used in these pipelines.

- **Classification:** two binary targets (CoV-1 and CoV-2), each on the same 505 variants from the cohort with variant-level immobilization greater than 350 RU. There are 248 CoV-1 positives and 241 CoV-2 positives. A CoV-2 positive can reflect either a usable measured K_D or response evidence retained only for classification. See the [label dictionary](../02-qc-datasets/README.md).
- **Affinity regression:** 228 variants with positive measured CoV-2 K_D values. The target is log10(K_D in µM). This model was trained on measurable affinity only; it is not a binding classifier and should not be treated as validated on nonbinders.

## What is inside

| Family | Structure |
| --- | --- |
| Additive logistic | L2-regularized logistic regression on one-hot columns |
| Pairwise logistic | Regularized logistic regression with one-hot main effects and pairwise features |
| Extra Trees | Ensemble of randomized classification trees |
| XGBoost | Boosted trees with a binary-logistic objective |
| RBF-SVM | Radial-basis classifier with probability estimates enabled |
| RBF-SVR | StandardScaler and radial-basis regression with C = 10, gamma = 0.001, and epsilon = 0.1 |

The [model file guide](README.md) describes the settings and fitted archives. Classifiers call a variant positive when its predicted binding probability reaches the model-specific threshold. Each final threshold is the median of the train-side MCC cutoffs from the five outer splits.

## How evaluation is recorded

- **Classifiers:** five stratified grouped outer folds, with hyperparameter selection by average precision and MCC-based thresholding conducted on outer training data. Each sequence has one saved held-out prediction per target and family. The [fold table](../03-model-evaluation/classification-outer-folds.csv) links every prediction to its outer fold by variant and antigen. Sort variants alphabetically and use StratifiedGroupKFold with component IDs with n_splits=5, shuffle=True and random_state=20260821 separately on each released label column. Inner folds use 20260821 plus the one-based outer fold index for tuning and 20261821 plus the same index for the independent threshold split. Final all-data settings were selected in a separate five-fold AP search before refitting on all 505 rows; its mean AP in the catalog is not the nested OOF metric.
- **Affinity** uses one grouped five-fold split with fold-specific inner tuning. Pooled metrics use one held-out prediction per variant. The [regression benchmark](../03-model-evaluation/encoding-comparison-methods.md) fits the scaler within each training split. A separate repeated five-fold search (three repeats, seed 20265821, 42 combinations) selected C = 10, gamma = 0.001 and epsilon = 0.1. The scaler and RBF-SVR were refitted on all 228 cases for the [retrospective library ranking](../README.md#analysis-version). Pass raw one-hot features directly to the saved pipeline.
- **Interpretation:** held-out predictions evaluate the processed cohorts within this study. Within each analysis cohort, connected components of five-residue sequences differing at most at one position per edge were kept together in outer folds. For classification, 505 sequences formed 423 components. StratifiedGroupKFold used seed 20260821 separately per antigen. Regression used shuffled GroupKFold with seed 20260821 for one five-fold split per cohort. Inner folds were ungrouped. Grouped outer folds were chosen to keep single-substitution neighbours together. These results do not on their own establish performance on new scaffolds, distinct sequence clusters, or prospective experiments.

The [metrics](../03-model-evaluation/evaluation_metrics.json) and the [recomputation script](../scripts/verify_evaluation.py) are provided separately from the models so predictions and observed labels can be inspected without loading an estimator.

## Using the saved models

Use the pinned [Python 3.11 environment](../scripts/requirements-classification.txt) for classifiers or the [Python 3.12 environment](../scripts/requirements-refit.txt) for regression. Extract [fitted_models.zip](fitted_models.zip) to a folder named `fitted_models`. Only deserialize trusted files: joblib is pickle-based and can execute code when loading. To avoid deserialization entirely, inspect the [JSON catalog](model_catalog.json) or run the refit scripts.

```python
import joblib
from pathlib import Path

def inspect_saved_model(model_filename):
    bundle = joblib.load(Path("fitted_models") / model_filename)
    model = bundle["pipeline"].named_steps["model"]
    return type(model).__name__, model.get_params(deep=False)

# Run each example in the matching environment.
# print(inspect_saved_model("Co2_additive_logistic.joblib"))
print(inspect_saved_model("actual_kd_rbf_svr_final.joblib"))
```

In each archive member, `pipeline` is the fitted scikit-learn pipeline; `best_params` and `training_variants` give the chosen parameters and the reference training order. Classifier bundles additionally record `nested_cv_median_train_only_threshold`. The affinity bundle records the transform and unit of the target.
