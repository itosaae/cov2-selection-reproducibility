# Analysis scripts

Run the commands below from the repository root. To inspect the published results directly, open the [evaluation data](../03-model-evaluation/) or [candidate ranking](../05-library-predictions/).

## Check the published results

To print the ten highest-ranked candidates and verify the full ranking, use Python 3.10 or later. These commands use only the standard library.

```sh
python3 scripts/reproduce_selection.py --top 10
python3 -m unittest discover -s scripts/tests -v
```

To recalculate held-out performance from the saved predictions and check the archived files, use Python 3.11 with the pinned packages.

```sh
python3 -m pip install -r scripts/requirements-classification.txt
python3 scripts/verify_evaluation.py
```

## Rerun an analysis

| Analysis | Command from the repository root | Output |
| --- | --- | --- |
| Binding classification | `python3 scripts/rebuild_classification.py` | Recomputed outer folds, held-out predictions and metrics in `recomputed-classification/`. |
| Affinity regression | `python3 scripts/rebuild_affinity.py` | Held-out affinity predictions in `recomputed-affinity.json`. |
| Learning curves | `python3 scripts/learning_curves.py` | Mean performance by training size in `learning.csv` and per-fold results in `learning-rows.csv`. |
| Final binding models | `python3 scripts/refit_classification.py` | Refits the classifiers and checks their library decisions against the saved predictions. |
| Final affinity model | `python3 scripts/refit_affinity.py 02-qc-datasets/affinity_training.json` | Refits the affinity regressor and checks its library predictions. |

The full environment above supports all five analyses. For the final affinity refit alone, [requirements-refit.txt](requirements-refit.txt) lists the smaller set of packages. Model settings are documented in the [model guide](../04-fitted-models/MODEL_CARD.md).
