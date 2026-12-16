# Antibody CDR-L1 screening data and models

Data and code accompanying *Quantitative experimental binding landscapes enable structure-independent engineering of antibody selectivity*.

| Folder | Contents |
| --- | --- |
| [01-spr-exports](01-spr-exports/) | BreviA library-screening measurements and immobilization records. |
| [02-qc-datasets](02-qc-datasets/) | Variant-level binding labels and measured affinities after quality control. |
| [03-model-evaluation](03-model-evaluation/) | Held-out predictions, performance metrics, encoding comparisons and learning curves. |
| [04-fitted-models](04-fitted-models/) | Final classifiers, affinity regressor and model settings. |
| [05-library-predictions](05-library-predictions/) | Predictions for the enumerated library and the ranked candidates. |

The repository root contains the analysis scripts and Python requirements. The [model guide](MODEL_CARD.md) describes the models and evaluation. The [reproducibility tests](reproducibility-tests/) check the candidate ranking.
