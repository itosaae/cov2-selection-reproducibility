# Comparison of sequence encodings

One-hot, BLOSUM62, IgT5, and ESM-2 (8M) were evaluated on the final binding labels for 505 variants (248 SARS-CoV-1 positives and 241 SARS-CoV-2 positives). Classification uses the same variant-level outer folds as the classifier-family evaluation for each antigen. For each shared one-hot classifier, held-out predictions agree with the classifier-family evaluation to floating-point precision. The affinity comparison uses 228 variants with measured SARS-CoV-2 affinities. The [candidate ranking](../05-library-predictions/) uses a final one-hot RBF-SVR trained on all 228 sequences.

| Resource | File |
| --- | --- |
| Methods and figure captions | [Methods](encoding-comparison-methods.md) |
| Binding classification outer folds by variant | [CSV](classification-outer-folds.csv) |
| Binding classification metrics | [CSV](encoding-classification-metrics.csv) |
| Affinity regression metrics | [CSV](encoding-affinity-metrics.csv) |
| Binding classification figure | [PDF](CoVFab_binding_encoding_comparison.pdf) |
| Affinity comparison figure | [PDF](CoVFab_affinity_encoding_comparison.pdf) |
| Affinity parity plots | [PDF](CoVFab_affinity_RBF_SVR_parity.pdf) |
| Held-out predictions, inputs, and code | [ZIP](CoVFab_encoding_comparison.zip) |
