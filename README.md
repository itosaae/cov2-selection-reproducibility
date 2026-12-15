# Antibody CDR-L1 binding and affinity: data and models

This research repository documents the 2025 sequence-based analysis of antibody binding to SARS-CoV-1 and SARS-CoV-2 nucleocapsid antigens. It provides the available original assay exports, processed training datasets, fitted models, held-out evaluation, and reference library predictions. The candidate shortlist is one downstream result.

## What to open

| Resource | What is available |
| --- | --- |
| [SPR measurement exports](spr-measurement-exports/README.md) | Data tables for binding, immobilization, and long/short analysis windows, indexed by screen run. |
| [Training datasets](training-datasets/) | [CoV-1 and CoV-2 binding labels for 505 variants](training-datasets/classification_training.json) and [CoV-2 measured K_D for 228 variants](training-datasets/affinity_training.json). |
| [Fitted models](fitted-models/) | [Model guide](MODEL_CARD.md), [settings and coefficients](fitted-models/model_catalog.json), and [11 fitted pipelines](fitted-models/fitted_models.zip). |
| [Held-out model evaluation](held-out-model-evaluation/) | [Performance metrics](held-out-model-evaluation/evaluation_metrics.json), [classification OOF predictions](held-out-model-evaluation/classification_oof.json), and [affinity OOF predictions](held-out-model-evaluation/affinity_oof.json). |
| [Library predictions and selection](library-predictions-and-selection/) | [72,000-variant SQLite snapshot](library-predictions-and-selection/selection.sqlite3), the reference ranking, SQL examples, and [source checksums](library-predictions-and-selection/publication_manifest.json). |
| [Reproducibility tests](reproducibility-tests/) | Tests for dataset hashes, the candidate ranking, and the measured affinity snapshot. |

## Reproduce and audit

Python 3.11 with the pinned scientific packages reproduces the refits. The first two commands also work with Python 3.10+ and no third-party packages.

```sh
python3 reproduce_selection.py --top 3
python3 -m unittest discover -s reproducibility-tests -v
python3 -m pip install -r requirements-classification.txt
python3 verify_evaluation.py
python3 refit_classification.py
python3 refit_affinity.py training-datasets/affinity_training.json
```

- The evaluation audit rebuilds the reported pooled classification ROC-AUC, average precision and MCC; affinity RMSE and Spearman correlation; and verifies the data and model checksums.
- The refits check the ten classifiers' binary decisions and the affinity regressor's log-scale predictions against the 72,000-variant reference. They use the published final hyperparameters directly, without rerunning the original grid searches. They do not load the saved model ZIP.

## Downstream candidate selection

In the original prospective selection, each of five classifier families cast one vote when its CoV-2 classifier predicts binding and its CoV-1 classifier predicts non-binding. These are model-family votes, not cross-validation fold votes. The 2,106 variants with four or five votes were ranked by ascending predicted log10(K_D in µM), with alphabetical tie-breaking. The first three in the table below were taken forward for experimental testing. The measured prospective validation outcomes are not included.

| Rank | Variant | Selectivity votes | Predicted CoV-2 K_D (µM) |
| ---: | --- | ---: | ---: |
| 1 | EYRAF | 4/5 | 1.66856 |
| 2 | DLAIV | 4/5 | 1.66924 |
| 3 | SLAIF | 5/5 | 1.70758 |

## CoV-1 label review

The active data and models incorporate the KTGVD correction and ten additional CoV-1 label revisions after review of the exported sensorgrams. Five variants changed from positive to negative and five from negative to positive in the follow-up review. STSID retains its prior label. The rerun yielded 2,201 candidates with at least four votes. See the [comparison with the original selection](library-predictions-and-selection/selection_comparison.json) and the [updated conference-setting metrics](held-out-model-evaluation/conference_summary.csv). The table above documents the historical prospective selection.

## Scope and release status

Computational inputs are ordered five-residue antibody CDR-L1 segments. The SPR tables are publication copies of workbook exports, not instrument-native acquisition files. Calendar dates, personnel names, and workbook metadata are not needed to interpret the measurements and are not included in these copies. Numerical continuous-time traces and original prospective-validation files are not included. Held-out model evaluation is distinct from prospective experimental validation. This repository is to remain **private** until the study authors approve public release; citation and license terms are pending.
