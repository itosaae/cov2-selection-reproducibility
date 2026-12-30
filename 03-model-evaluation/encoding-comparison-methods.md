### Comparison of sequence encodings

Within each analysis cohort, connected components of five-residue sequences differing at most at one position per edge were kept together in outer folds. For classification, 505 sequences formed 423 components. StratifiedGroupKFold used seed 20260821 separately per antigen. Regression used shuffled GroupKFold with seed 20260821 for one five-fold split per cohort. Inner folds were ungrouped. Grouped outer folds were chosen to keep single-substitution neighbours together.

One-hot and BLOSUM62 encodings of the five variable residues (VL31–VL35) were compared with embeddings from IgT5 (Exscientia/IgT5) and ESM-2 (facebook/esm2_t6_8M_UR50D). For ESM-2, each variant was embedded in the same full-length light-chain variable-domain background. For IgT5, the heavy- and light-chain variable-domain sequences were provided together, separated by a chain separator token. Final-layer vectors were taken at VL31–VL35 for both models. The five vectors were concatenated in sequence order to give 1,600 ESM-2 features or 5,120 IgT5 features per variant. The pretrained model weights were held fixed.

The classification comparison used the same 505 variants as the classifier-family comparison, with 248 SARS-CoV-1 positives and 241 SARS-CoV-2 positives. For each antigen, the five outer folds from the classifier-family comparison were fixed by variant ID in `inputs/classification_outer_folds.csv`. All encoding–classifier combinations shared these folds within an antigen. CDR-L1 features were used directly for classification without feature standardization or PCA, matching the preprocessing of the shared one-hot classifiers.

Additive logistic regression used an L2 penalty and searched C = 0.03, 0.1, 0.3, and 1.0. RBF-SVM searched C = 0.1, 1, and 10 and gamma = scale, 0.01, and 0.1. Both models included unweighted and class-balanced fits. Hyperparameters were chosen by average precision in fourfold stratified inner cross-validation. Within each outer training set, the decision threshold maximized the Matthews correlation coefficient on predictions from a separate fourfold stratified split after selecting the hyperparameters. ROC-AUC, average precision, and MCC were calculated from pooled held-out outer-fold predictions.

### Affinity measurements and input features

All regressors used the same 228 measured SARS-CoV-2 affinities in the order of the affinity training file. The two cohorts share 219 sequences. Nine additional sequences had accepted affinity measurements and maximum immobilization levels of 248.5–344.8 RU. These sequences fell below the classification cutoff (>350 RU) and enter regression only. The classification set has 286 other sequences. The union contains 514 distinct IDs.

The raw regression matrices use VL31–VL35 in order. Both the one-hot and BLOSUM62 matrices have five blocks of 20 columns in ACDEFGHIKLMNPQRSTVWY order. The BLOSUM62 columns follow the substitution lookup in the classification feature bank. The reference variable domains have 111 heavy-chain and 112 light-chain residues. Across all 505 domain records, the heavy chain and the light-chain residues outside zero-based positions 30–34 were identical. The nine additional VL sequences were reconstructed on this background.

The shared sequences use the archived embeddings. For the nine additional records, the frozen IgT5 encoder received the space-separated VH and VL sequences separated by `</s>`. ESM-2 received the complete VL sequence. Inference used evaluation mode with no gradients or truncation. After removal of special and padding tokens, the residue tokens were checked against both domain lengths and residue identities. The five final-layer vectors (1,024 dimensions per residue for IgT5, 320 for ESM-2 layer 6) were concatenated. Extraction used CPU float16 for IgT5 and float32 for ESM-2, with float32 storage. Seven shared sequences were re-embedded per model to check agreement. Regression was performed in float64 with all columns retained.

### Regression evaluation

The outcome was log₁₀(Kᴅ/µM). The 203 connected components were assigned to five outer test folds containing 46, 46, 47, 44 and 45 sequences. For each outer fold f (1–5), shuffled fourfold KFold used seed 20260821 + f. GridSearchCV minimized mean inner RMSE. A StandardScaler centered and scaled each column inside each training split. After tuning, the entire pipeline was fitted on the outer training set to predict its held-out fold. This procedure included both tree regressors. The response received only the log transform.

The model comparison used one-hot inputs for Ridge, Elastic Net, RBF-SVR, Extra Trees and Histogram Gradient Boosting. Ridge and RBF-SVR were also fitted on BLOSUM62 and both embeddings. Both comparisons reuse the same one-hot predictions. The 42 RBF-SVR settings combined C in {1, 3, 10}, epsilon in {0.05, 0.1} and gamma in {scale, 0.00001, 0.0001, 0.001, 0.01, 0.03, 0.1}. The gamma option `scale` controls kernel width. All settings, including other grids, are listed in `results/manifest.json`.

Pooled metrics use one prediction per sequence. Fold summaries use the arithmetic mean and sample SD of the five scores. A prediction within twofold has absolute log error at most log₁₀(2). A constant prediction or outcome leaves the corresponding correlation undefined. Such cells are empty and the summary reports the number of defined Spearman scores. For the library, a separate 5-fold search repeated three times with seed 20265821 selected the final one-hot RBF-SVR pipeline, which was refitted on all 228 sequences.

### Figure captions

**Binding classification across sequence encodings.** Average precision and ROC-AUC were computed from pooled held-out predictions for 505 CDR-L1 variants. The numbers of positive variants were 248 for SARS-CoV-1 and 241 for SARS-CoV-2. All combinations shared the classifier-family outer folds for the corresponding antigen.

**Affinity prediction across encodings.** Bars show pooled RMSE and Spearman’s ρ for 228 sequences. The RBF-SVR parity plots show measured and held-out log affinities with a dashed identity line.

**One-hot model comparison.** Points and labels show individual held-out predictions and pooled metrics. The final panel reports the mean and sample SD of RMSE across outer folds.

**Learning curves.** With outer tests fixed, a shared permutation of each training set (seed 20265821 + f) supplied nested subsets of 10, 20, 40, 60, 80 and 100%. Each subset used its original row order. Scaling and inner tuning were repeated at each size. Full-size predictions are those of the main comparison. The horizontal axis gives the mean number of training sequences. Figure 6 shows the two additive logistic classifiers and the one-hot RBF-SVR, with error bars for one sample SD. The regression curves show fold means and SDs separately for all five models.

**Position contributions.** The change in held-out RMSE was measured relative to the fitted one-hot RBF-SVR in each fold. Each position’s 20 columns were permuted jointly within the test set 100 times. For omission, the scaler and regressor were refitted without the block using that fold’s selected settings. Bars summarize fold means with sample SDs. These measures describe prediction dependence on the input positions.
