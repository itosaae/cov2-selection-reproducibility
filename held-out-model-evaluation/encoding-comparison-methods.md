### Comparison of sequence encodings

One-hot and BLOSUM62 encodings of the five variable residues (VL31–VL35) were compared with embeddings from IgT5 (Exscientia/IgT5) and ESM-2 (facebook/esm2_t6_8M_UR50D). For ESM-2, each variant was embedded in the same full-length light-chain variable-domain background. For IgT5, the heavy- and light-chain variable-domain sequences were provided together, separated by a chain separator token. Final-layer vectors were taken at VL31–VL35 for both models. The five vectors were concatenated in sequence order to give 1,600 ESM-2 features or 5,120 IgT5 features per variant. The pretrained model weights were held fixed.

The four encodings were compared on the same 505 sequences for binding classification and on the same 219 sequences for SARS-CoV-2 affinity regression. For classification, regularized logistic regression and an RBF-SVM were evaluated with five stratified outer folds and four stratified inner folds. Hyperparameters were selected by average precision. The classification threshold was selected by maximizing the Matthews correlation coefficient using separate four-fold predictions within each outer training set. For regression, ridge regression and RBF-SVR were evaluated in five repeats of nested cross-validation with five outer folds and four inner folds. Hyperparameters were selected by mean inner-fold RMSE on the log₁₀(KD/µM) scale. PLM embeddings were used directly without PCA. The RBF-SVR grid included C values of 1, 3, and 10, ε values of 0.05 and 0.10, and γ values of `scale`, 0.00001, 0.0001, 0.001, 0.01, 0.03, and 0.10. The same grid was used for all encodings. Within each task, the same folds were used across encodings. Feature standardization, where used, was fitted within each training fold.

### Scope of the comparisons

The encoding comparisons were evaluated separately from library scoring. The models used to select prospective candidates were trained on one-hot representations of the five variable residues.

### Figure captions

**Binding classification across sequence encodings.** Average precision and ROC-AUC were calculated from the pooled held-out predictions for 505 CDR-L1 variants. The numbers of positive variants were 249 for SARS-CoV-1 and 241 for SARS-CoV-2.

**SARS-CoV-2 affinity prediction across sequence encodings.** Bars show mean RMSE and Spearman correlation across five repeats of nested cross-validation for 219 variants. Error bars show the standard deviation across repeats.

**Held-out SARS-CoV-2 affinity predictions.** Each point represents one of 219 variants. The predicted log affinity was averaged over its five held-out predictions before plotting. The reported metrics were calculated from these averages.
