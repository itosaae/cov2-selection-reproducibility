# Comparison of sequence encodings

The held-out comparison uses one-hot, BLOSUM62, IgT5, and ESM-2 (8M) features. Binding classification uses the final labels for 505 variants. Affinity regression reports ridge and RBF-SVR on the same 219 variants in each encoding. The embeddings are used directly. The one-hot models used for prospective candidate selection are documented in the model card and fitted-models directory.

| Resource | File |
| --- | --- |
| Methods and figure captions | [Methods](encoding-comparison-methods.md) |
| Binding classification metrics | [CSV](encoding-classification-metrics.csv) |
| Affinity regression metrics | [CSV](encoding-affinity-metrics.csv) |
| Binding classification figure | [PDF](CoVFab_binding_encoding_comparison.pdf) |
| Affinity comparison figure | [PDF](CoVFab_affinity_encoding_comparison.pdf) |
| Affinity parity plots | [PDF](CoVFab_affinity_RBF_SVR_parity.pdf) |
| Held-out predictions, inputs, and code | [ZIP](CoVFab_encoding_comparison.zip) |
