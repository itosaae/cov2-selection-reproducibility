# Antibody CDR-L1 binding and affinity: data and models

This research repository documents the sequence-based analysis of antibody binding to SARS-CoV-1 and SARS-CoV-2 nucleocapsid antigens. It provides publication copies of the available assay tables, processed training datasets, fitted models, held-out evaluation, and reference library predictions. The model outputs and code are provided to reproduce the complete ranking of the variants that passed the binding filter.

## What to open

| Resource | What is available |
| --- | --- |
| [SPR measurement exports](spr-measurement-exports/README.md) | Data tables for binding, immobilization, and long/short analysis windows, indexed by screen run. |
| [Training datasets](training-datasets/) | [CoV-1 and CoV-2 binding labels for 505 variants](training-datasets/classification_training.json) and [CoV-2 measured K_D for 228 variants](training-datasets/affinity_training.json). |
| [Fitted models](fitted-models/) | [Model guide](MODEL_CARD.md), [settings and coefficients](fitted-models/model_catalog.json), and [11 fitted pipelines](fitted-models/fitted_models.zip). |
| [Held-out model evaluation](held-out-model-evaluation/) | [Performance metrics](held-out-model-evaluation/evaluation_metrics.json), [classification OOF predictions](held-out-model-evaluation/classification_oof.json), and [affinity OOF predictions](held-out-model-evaluation/affinity_oof.json). |
| [Library predictions and selection](library-predictions-and-selection/) | [72,000-variant SQLite snapshot](library-predictions-and-selection/selection.sqlite3), the reference ranking, SQL examples, and [source checksums](library-predictions-and-selection/publication_manifest.json). |
| [Reproducibility tests](reproducibility-tests/) | Tests for dataset hashes, the complete ranking, and the measured affinity snapshot. |

## Reproduce and audit

Python 3.11 with the pinned scientific packages reproduces the refits. The first two commands also work with Python 3.10+ and no third-party packages.

```sh
python3 reproduce_selection.py --top 2106 > library_ranking.json
python3 -m unittest discover -s reproducibility-tests -v
python3 -m pip install -r requirements-classification.txt
python3 verify_evaluation.py
python3 refit_classification.py
python3 refit_affinity.py training-datasets/affinity_training.json
```

- The evaluation audit rebuilds the reported pooled classification ROC-AUC, average precision and MCC; affinity RMSE and Spearman correlation; and verifies the data and model checksums.
- The refits check the ten classifiers' binary decisions and the affinity regressor's log-scale predictions against the 72,000-variant reference. They use the published final hyperparameters directly, without rerunning the original grid searches. They do not load the saved model ZIP.

## Library ranking and reproducibility

A classification model family gave one vote when it predicted CoV-2 binding and CoV-1 non-binding. Of the 72,000 library variants, the 2,106 with at least four votes were ranked by increasing predicted CoV-2 K_D, with ties resolved in alphabetical sequence order.

The reproduction script recalculates the votes for all 72,000 variants and checks each of the 2,106 ranks against the stored reference. The command above writes the complete ranking. Three variants from the top of the ranking were measured by SPR in an initial prospective experiment.

## Scope and release status

Computational inputs are ordered five-residue antibody CDR-L1 segments. The SPR tables are publication copies of workbook exports, not instrument-native acquisition files. Calendar dates, personnel names, and workbook metadata are not needed to interpret the measurements and are not included in these copies. Numerical continuous-time traces and original prospective-validation files are not included. Held-out model evaluation is distinct from prospective experimental validation. This repository is to remain **private** until the study authors approve public release; citation and license terms are pending.

## Comparison of sequence encodings

The [held-out encoding comparison](held-out-model-evaluation/encoding-comparison.md) provides Methods, predictions, metrics, and figures for one-hot, BLOSUM62, IgT5, and ESM-2 (8M). It includes classification for 505 variants and affinity regression for 219 variants. The fitted one-hot models above are the models used to rank the prospective library.

