### Comparison of sequence encodings

Within each analysis cohort, connected components of five-residue sequences differing at most at one position per edge were kept together in outer folds. For classification, 505 sequences formed 423 components. StratifiedGroupKFold used seed 20260821 separately per antigen. Regression used shuffled GroupKFold with seed 20260821 for one five-fold split per cohort. Inner folds were ungrouped. Grouped outer folds were chosen to keep single-substitution neighbours together. The ranking was fixed before the planned prospective validation.

One-hot and BLOSUM62 encodings of the five variable residues (VL31–VL35) were compared with embeddings from IgT5 (Exscientia/IgT5) and ESM-2 (facebook/esm2_t6_8M_UR50D). For ESM-2, each variant was embedded in the same full-length light-chain variable-domain background. For IgT5, the heavy- and light-chain variable-domain sequences were provided together, separated by a chain separator token. Final-layer vectors were taken at VL31–VL35 for both models. The five vectors were concatenated in sequence order to give 1,600 ESM-2 features or 5,120 IgT5 features per variant. The pretrained model weights were held fixed.

The classification comparison used the same 505 variants as the classifier-family comparison, with 248 SARS-CoV-1 positives and 241 SARS-CoV-2 positives. For each antigen, the five outer folds from the classifier-family comparison were fixed by variant ID in `inputs/classification_outer_folds.csv`. All encoding–classifier combinations shared these folds within an antigen. CDR-L1 features were used directly for classification without feature standardization or PCA, matching the preprocessing of the shared one-hot classifiers. Affinity models used the existing preprocessing and the same 219 matched variants across encodings.

Additive logistic regression used an L2 penalty and searched C = 0.03, 0.1, 0.3, and 1.0. RBF-SVM searched C = 0.1, 1, and 10 and gamma = scale, 0.01, and 0.1. Both models included unweighted and class-balanced fits. Hyperparameters were chosen by average precision in fourfold stratified inner cross-validation. Within each outer training set, the decision threshold maximized the Matthews correlation coefficient on predictions from a separate fourfold stratified split after selecting the hyperparameters. ROC-AUC, average precision, and MCC were calculated from pooled held-out outer-fold predictions.

Ridge regression and RBF-SVR were evaluated on the same 219 measured affinities using one round of nested cross-validation with five outer folds and four inner folds. Hyperparameters were selected by mean inner-fold RMSE on the log₁₀(KD/µM) scale. PLM embeddings were used without PCA. The RBF-SVR grid included C = 1, 3, and 10, epsilon = 0.05 and 0.10, and gamma = scale, 0.00001, 0.0001, 0.001, 0.01, 0.03, and 0.10. The same grids and splits were used across encodings. All four encodings were standardized within each regression training fold. The separate 228-variant analysis used unscaled one-hot features.

### Figure captions

**Binding classification across sequence encodings.** Average precision and ROC-AUC were computed from pooled held-out predictions for 505 CDR-L1 variants. The numbers of positive variants were 248 for SARS-CoV-1 and 241 for SARS-CoV-2. All encoding–classifier combinations used the classifier-family outer folds for the corresponding antigen.

**SARS-CoV-2 affinity prediction across sequence encodings.** Bars show mean RMSE and Spearman correlation across one round of nested cross-validation for 219 variants. Error bars show the standard deviation across repeats.

**Held-out SARS-CoV-2 affinity predictions.** Each point represents one of 219 variants. Each variant contributes one held-out prediction.
