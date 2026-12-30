# Antibody CDR-L1 screening data and models

Data and code accompanying *Quantitative experimental binding landscapes enable structure-independent engineering of antibody selectivity*.

| Folder | Contents |
| --- | --- |
| [01-spr-exports](01-spr-exports/) | BreviA library-screening measurements and immobilization records. |
| [02-qc-datasets](02-qc-datasets/) | Variant-level binding labels and measured affinities after quality control. |
| [03-model-evaluation](03-model-evaluation/) | Held-out predictions, performance metrics, encoding comparisons and learning curves. |
| [04-fitted-models](04-fitted-models/) | Final classifiers, affinity regressor and model settings. |
| [05-library-predictions](05-library-predictions/) | Predictions for the enumerated library and the ranked candidates. |
| [scripts](scripts/) | Python code and instructions for reproducing the analyses. |

## Analysis version

The current [affinity results](03-model-evaluation/) and [candidate ranking](05-library-predictions/) are a retrospective reanalysis. All regression pipelines use training-fold standardization and 228 measured affinities. The [original candidate selection record](https://github.com/itosaae/cov2-selection-reproducibility/tree/8aef1bf2d76f79ecb89006556e7d956a5f3ebf30/05-library-predictions) is preserved at commit `8aef1bf2d76f79ecb89006556e7d956a5f3ebf30`. Binding classification uses the original 505 sequences and all ten saved classifiers.
