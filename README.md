# Antibody CDR-L1 binding and affinity: data and models

This research repository documents the 2025 sequence-based analysis of antibody binding to SARS-CoV-1 and SARS-CoV-2 nucleocapsid antigens. It provides processed training datasets, fitted models and settings, held-out evaluation records, and the reference library predictions. The candidate shortlist is one downstream result.

## What to open

| I want to… | Start here |
| --- | --- |
| See the classification training set | [505 variants with CoV-1 and CoV-2 binding labels](data/classification_training.json) |
| See the affinity training set | [228 variants with measured CoV-2 K_D in µM](data/affinity_training.json) |
| Inspect a model without downloading anything | [Model guide](MODEL_CARD.md) · [parameters, thresholds, logistic coefficients, and fitted summaries](data/model_catalog.json) |
| Load the fitted models | [11 original fitted pipelines (ZIP)](data/fitted_models.zip) · [loading example and version requirements](MODEL_CARD.md#using-the-saved-models) |
| Review model performance or replot it | [Evaluation metrics](data/evaluation_metrics.json) · [classification OOF predictions](data/classification_oof.json) · [affinity OOF predictions](data/affinity_oof.json) |
| Query predictions for the whole library | [72,000-variant SQLite snapshot](data/selection.sqlite3) · [data dictionary and SQL examples](data/README.md) |
| Trace the sources and check file integrity | [Publication manifest](data/publication_manifest.json) · [original ranking manifest](data/manifest.json) |

## Reproduce and audit

Python 3.11 with the pinned scientific packages reproduces the refits. The first two commands also work with Python 3.10+ and no third-party packages.

```sh
python3 reproduce_selection.py --top 3
python3 -m unittest discover -s tests -v
python3 -m pip install -r requirements-classification.txt
python3 verify_evaluation.py
python3 refit_classification.py
python3 refit_affinity.py data/affinity_training.json
```

- The evaluation audit rebuilds the reported pooled classification ROC-AUC, average precision and MCC; affinity RMSE and Spearman correlation; and verifies the data and model checksums.
- The refits check the ten classifiers' binary decisions and the affinity regressor's log-scale predictions against the 72,000-variant reference. They use the published final hyperparameters directly, without rerunning the original grid searches. They do not load the saved model ZIP.

## Downstream candidate selection

Each of five classifier families casts one vote when its CoV-2 classifier predicts binding and its CoV-1 classifier predicts non-binding. These are model-family votes, not cross-validation fold votes. The 2,106 variants with four or five votes were ranked by ascending predicted log10(K_D in µM), with alphabetical tie-breaking. The first three were taken forward for experimental testing. The measured prospective validation outcomes are not included.

| Rank | Variant | Selectivity votes | Predicted CoV-2 K_D (µM) |
| ---: | --- | ---: | ---: |
| 1 | EYRAF | 4/5 | 1.66856 |
| 2 | DLAIV | 4/5 | 1.66924 |
| 3 | SLAIF | 5/5 | 1.70758 |

## Scope and release status

Inputs are ordered five-residue antibody CDR-L1 segments. This repository contains processed labels and predictions, not raw instrument traces, lab workbooks, full-length sequences, model-training inputs for other sequence representations, or results from the prospective testing. Held-out model evaluation is distinct from prospective experimental validation. This repository is to remain **private** until the study authors approve public release; citation and license terms are pending.
