# Reproducing the analyses

Run commands from the repository root. The ranking script requires only the Python standard library. It recalculates all 72,000 vote counts and checks the full ordering of the 1,799 candidates.

```sh
python scripts/reproduce_selection.py --top 10
```

## Affinity regression and verification

Use Python 3.12 with [requirements-refit.txt](requirements-refit.txt). The evaluation and refit commands use the same regression definitions in [affinity.py](affinity.py). The archive includes this source as `benchmark.py`.

```sh
python -m pip install -r scripts/requirements-refit.txt
python -m unittest discover -s scripts/tests -v
python scripts/verify_evaluation.py
python scripts/rebuild_affinity.py --jobs 5
python scripts/refit_affinity.py
```

The rebuild extracts the [standalone package](../03-model-evaluation/CoVFab_encoding_comparison.zip) into a temporary directory, checks the four matrices against [the 228 records](../02-qc-datasets/affinity_training.json), removes saved regression results and fits all eleven conditions. It writes new predictions, metrics, figures, learning curves and a rebuilt ZIP to `recomputed-affinity/`. The original outer fold assignments are checked by ID. The packaged features are sufficient for this analysis. See the archive README for optional embedding extraction from local reference domains and checkpoints.

For a separate learning-curve run, use `python scripts/learning_curves.py --output curves`. It refits all five one-hot regressors and checks both classification curves against the released values. The full-size folds are shared with the main comparison.

The final refit performs a separate repeated search and checks every saved log prediction and rank. To write the model archive, catalog, SQLite database, ranking and selection manifest in a separate directory, run `python scripts/refit_affinity.py --output refitted`. Use the corresponding [model environment](../04-fitted-models/MODEL_CARD.md) for deserialization.

## Binding classification

Use a separate Python 3.11 environment for the original binding classifiers.

```sh
python -m pip install -r scripts/requirements-classification.txt
python scripts/rebuild_classification.py
python scripts/refit_classification.py
```

The first analysis writes the classification folds, held-out predictions and metrics to `recomputed-classification/`. The second checks all ten classifiers against the library decisions.
