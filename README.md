# Antibody CDR-L1 binding and affinity: data and models

This repository accompanies the study of antibody selectivity between SARS-CoV-1 and SARS-CoV-2 nucleocapsid antigens. It connects SPR screening exports, the datasets used for training, held-out model evaluation, and the final computational candidate ranking.

## Start with the result you want to check

| What you want to check | Open this first | What you will find |
| --- | --- | --- |
| SPR library screening records | [SPR export index](spr-measurement-exports/README.md) | Excel exports for the three screening runs, including immobilization and kinetic fitting tables. |
| What went into training | [Training data and label definitions](training-datasets/README.md) | Binding labels for 505 variants and measured CoV-2 affinity for 228 variants. The five-residue variant identifier joins the processed datasets. |
| Figure 4 and classifier performance | [Evaluation metrics](held-out-model-evaluation/evaluation_metrics.json) | Summary metrics from out-of-fold predictions. The [evaluation guide](held-out-model-evaluation/README.md) describes the individual predictions behind the ROC and affinity plots. |
| Supplementary encoding comparisons | [Classification metrics](held-out-model-evaluation/encoding-classification-metrics.csv) and [affinity metrics](held-out-model-evaluation/encoding-affinity-metrics.csv) | The binding comparison uses common outer folds within each antigen. The affinity comparison uses the same 219 variants across encodings. |
| Table 3 and final candidate ranking | [Ranking and vote rule](#downstream-candidate-selection) | The top candidates, their votes, and their predicted CoV-2 affinity. The [selection archive](library-predictions-and-selection/) contains the full computational results. |
| Model settings or saved models | [Model files and field definitions](fitted-models/README.md) | The catalog documents feature encoding, model settings, and classification cutoffs. The separate ZIP contains the eleven fitted models. |

### How to read the values

- **Measured data:** the affinity training file reports experimental CoV-2 K_D in µM. A binding label is a binary classification target.
- **Held-out predictions:** each prediction is made for a variant excluded from that fit. These predictions are used to calculate the performance metrics.
- **Library predictions:** the final fitted models score the enumerated sequences. Their affinity estimates and votes are computational outputs. The prospective SPR measurements are reported in the manuscript.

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

The final models scored 72,000 variants using the final training labels. Each of five classifier families cast one vote when its CoV-2 classifier predicted binding and its CoV-1 classifier predicted non-binding. The 2,201 variants with at least four votes were ranked by ascending predicted log10(K_D in µM), with alphabetical tie-breaking. The table shows the ten highest-ranked variants from this computational analysis.

| Rank | Variant | Selectivity votes | Predicted CoV-2 K_D (µM) |
| ---: | --- | ---: | ---: |
| 1 | DLAIV | 5/5 | 1.66924 |
| 2 | SLAIF | 4/5 | 1.70758 |
| 3 | DLAFV | 4/5 | 1.73135 |
| 4 | ELAIV | 5/5 | 1.74704 |
| 5 | ELAFV | 5/5 | 1.84102 |
| 6 | ELSIS | 4/5 | 1.85672 |
| 7 | DLAVV | 4/5 | 1.97551 |
| 8 | DLRLF | 4/5 | 2.11173 |
| 9 | ELAVV | 5/5 | 2.12068 |
| 10 | DLASV | 5/5 | 2.20120 |
| … | … | … | … |

DLAFV is prioritized for follow-up SPR testing.

The table summarizes the final computational analysis. The earlier prospective SPR experiment used a separate candidate shortlist.

## Scope and release status

Computational inputs are ordered five-residue antibody CDR-L1 segments. The SPR tables are publication copies of workbook exports, not instrument-native acquisition files. Calendar dates, personnel names, and workbook metadata are not needed to interpret the measurements and are not included in these copies. Numerical continuous-time traces and original prospective-validation files are not included. Held-out model evaluation is distinct from prospective experimental validation. This repository is to remain **private** until the study authors approve public release; citation and license terms are pending.
