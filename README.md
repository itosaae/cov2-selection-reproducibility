# Reproducing candidate selection for CoV-2 nucleocapsid binding

This package reproduces the computational selection of three antibody CDR-L1 variants that were taken forward to experimental testing. It uses the frozen outputs of the 2025 classifier and affinity models. It does not report the results of that experimental testing.

## Quick start

Use Python 3.10 or later. The ranking audit requires no third-party packages.

```sh
python3 reproduce_selection.py
python3 -m unittest discover -s tests -v
```

The audit checks the five paired classifier decisions for each of the 72,000 library entries, recomputes the complete 2,106-row ranking, and checks that its order matches the reference. Use `--top 211` to inspect the top 10% of the eligible pool.

| Rank in the eligible pool | CDR-L1 variant | Selectivity votes | Predicted CoV-2 K_D (µM) |
| ---: | --- | ---: | ---: |
| 1 | EYRAF | 4/5 | 1.66856 |
| 2 | DLAIV | 4/5 | 1.66924 |
| 3 | SLAIF | 5/5 | 1.70758 |

## Selection rule

Each of five classifier families casts one selectivity vote only when that family calls the variant **CoV-2 binding and CoV-1 non-binding**. This is neither an independent vote across folds nor a subtraction of marginal vote counts. Retain variants with four or five votes. Rank those variants by ascending predicted log10(K_D in µM), with alphabetical variant order as the tie-breaker. The top three in this ranking were tested experimentally. The top-10% list uses a ceiling of 0.10 × 2,106 = 211 entries. It is not a 5/5-only list.

## Scope of reproducibility

- **Included:** five paired binary decisions and frozen CoV-2 affinity predictions for 72,000 antibody variants, the complete reference ranking, the 228 processed measured-K_D training records, and verification code.
- **Affinity refit:** run `python3 -m pip install -r requirements-refit.txt`, then `python3 refit_affinity.py data/affinity_training.json`. The script refits the model from the measured training records and checks scores against all 72,000 stored predictions.
- **Not included:** raw instrument data, original lab workbooks, classifier training data, serialized models, experimental validation data, or full antibody sequences. The frozen classifier outputs can be audited, but this package does not independently regenerate classification from raw data.

See [the data dictionary](data/README.md) for the schema and provenance. This repository is intended to remain private until the study authors approve public release.
