# Data and code for antibody selectivity between SARS-CoV-1 and SARS-CoV-2

This repository accompanies *Quantitative experimental binding landscapes enable structure-independent engineering of antibody selectivity*. It contains the BreviA library-screening tables, the processed CDR-L1 datasets, and the code and predictions used to evaluate the models and rank 72,000 variants.

## Find a manuscript result

| Manuscript item | Data and code | What to check |
| --- | --- | --- |
| Figure 3 · Library screen | [SPR export guide and workbooks](spr-measurement-exports/README.md) · [training datasets and label definitions](training-datasets/README.md) | Three 384-position runs. Of 505 variants used for classification, 248 were positive for SARS-CoV-1 and 241 for SARS-CoV-2. |
| Figure 4 · Table 2 · Supplementary Table S1 | [Figure 4](held-out-model-evaluation/Fig4.pdf) · [held-out metrics](held-out-model-evaluation/evaluation_metrics.json) · [per-variant predictions](held-out-model-evaluation/README.md) | Additive logistic regression gave ROC-AUCs of 0.804 and 0.767. Across 228 measured SARS-CoV-2 affinities, pooled predictions gave RMSE 0.474 and Spearman ρ 0.622 on the log₁₀(Kᴅ/µM) scale. |
| Table 3 · Candidate ranking | [Top ten candidates and selection rule](library-predictions-and-selection/README.md) | Of 72,000 variants, 1,799 received at least four votes and 904 received all five. The three highest-ranked variants were DLAIV, SLAIF and ELAIV. |
| Figure 6 · Learning curves | [Figure 6](held-out-model-evaluation/Fig6.pdf) · [summary CSV](held-out-model-evaluation/learning.csv) · [per-fold CSV](held-out-model-evaluation/learning-rows.csv) | Means and sample standard deviations across the five outer folds at each training size. |
| Supplementary Table S2 · Sequence encodings | [Classification CSV](held-out-model-evaluation/encoding-classification-metrics.csv) · [affinity CSV](held-out-model-evaluation/encoding-affinity-metrics.csv) · [methods and analysis files](held-out-model-evaluation/encoding-comparison.md) | The classification comparison uses 505 variants. The regression comparison uses the same 219 measured variants across all four encodings. |

The SPR workbooks cover the focused-library screen. Figure 5 and Table 4 report the separate prospective experiments in the manuscript.

## Reproduce the results

From the repository root, the following commands recalculate Table 3 from the stored predictions and check the full ranking. They require Python 3.10 or later and use the standard library.

```sh
python3 reproduce_selection.py --top 10
python3 -m unittest discover -s reproducibility-tests -v
```

To recalculate the held-out metrics and verify the archived files, use Python 3.11 and the pinned dependencies.

```sh
python3 -m pip install -r requirements-classification.txt
python3 verify_evaluation.py
```

The [model guide](MODEL_CARD.md) describes the grouped outer folds and model settings. To rerun the analyses, use [classification](rebuild_classification.py), [affinity regression](rebuild_affinity.py), or [learning curves](learning_curves.py). The [fitted-model guide](fitted-models/README.md) links the ten classifiers and the affinity regressor. The final models can also be refitted with the following commands.

```sh
python3 refit_classification.py
python3 refit_affinity.py training-datasets/affinity_training.json
```
