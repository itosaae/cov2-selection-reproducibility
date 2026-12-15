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
python3 reproduce_selection.py --top 10
python3 -m unittest discover -s reproducibility-tests -v
python3 -m pip install -r requirements-classification.txt
python3 verify_evaluation.py
python3 refit_classification.py
python3 refit_affinity.py training-datasets/affinity_training.json
```

- The evaluation audit rebuilds the reported pooled classification ROC-AUC, average precision and MCC; affinity RMSE and Spearman correlation; and verifies the data and model checksums.
- The refits check the ten classifiers' binary decisions and the affinity regressor's log-scale predictions against the 72,000-variant reference. They use the published final hyperparameters directly, without rerunning the original grid searches. They do not load the saved model ZIP.

## Downstream candidate selection

In the original prospective selection, each of five classifier families cast one vote when its CoV-2 classifier predicts binding and its CoV-1 classifier predicts non-binding. These are model-family votes, not cross-validation fold votes. The 2,106 variants with four or five votes were ranked by ascending predicted log10(K_D in µM), with alphabetical tie-breaking. The table shows the top 10 candidates. The top three (EYRAF, DLAIV, and SLAIF) were taken forward for experimental testing. The measured prospective validation outcomes are not included.

| Rank | Variant | Selectivity votes | Predicted CoV-2 K_D (µM) |
| ---: | --- | ---: | ---: |
| 1 | EYRAF | 4/5 | 1.66856 |
| 2 | DLAIV | 4/5 | 1.66924 |
| 3 | SLAIF | 5/5 | 1.70758 |
| 4 | ELAIV | 5/5 | 1.74704 |
| 5 | ELSAV | 5/5 | 1.75983 |
| 6 | EDAIV | 4/5 | 1.78742 |
| 7 | ELAFV | 5/5 | 1.84102 |
| 8 | ELSIS | 5/5 | 1.85672 |
| 9 | ELTFV | 4/5 | 1.97286 |
| 10 | DLAVV | 4/5 | 1.97551 |
| … | … | … | … |

## Analysis versions

The manuscript analysis yielded 2,201 candidates with at least four votes. The [selection comparison](library-predictions-and-selection/selection_comparison.json) records their relationship to the experimental shortlist. The table above documents the prospective candidate selection. The data and results used at the time of selection are available in the [prospective selection snapshot](https://github.com/itosaae/cov2-selection-reproducibility/tree/c600d59).

## Scope and release status

Computational inputs are ordered five-residue antibody CDR-L1 segments. The SPR tables are publication copies of workbook exports, not instrument-native acquisition files. Calendar dates, personnel names, and workbook metadata are not needed to interpret the measurements and are not included in these copies. Numerical continuous-time traces and original prospective-validation files are not included. Held-out model evaluation is distinct from prospective experimental validation. This repository is to remain **private** until the study authors approve public release; citation and license terms are pending.
