# Library predictions and candidate selection

[selection.sqlite3](selection.sqlite3) stores final predictions for 72,000 library variants and the complete 2,106-variant eligible ranking.

| Table or field | Interpretation |
| --- | --- |
| `library_predictions.variant` | Ordered five-residue antibody CDR-L1 library identifier |
| `library_predictions.co1_*`, `co2_*` | Binary library predictions for one antigen and classifier family |
| `library_predictions.stored_selectivity_votes` | Number of model families that called CoV-2 binding and CoV-1 non-binding |
| `library_predictions.predicted_log10_kd_um` | Predicted log10(CoV-2 K_D in µM), not a measurement |
| `reference_ranking.rank`, `variant` | One-based rank and variant in the eligible pool |

```sh
sqlite3 -readonly library-predictions-and-selection/selection.sqlite3 '.schema'
sqlite3 -readonly -header library-predictions-and-selection/selection.sqlite3 'SELECT stored_selectivity_votes AS votes, count(*) AS n FROM library_predictions GROUP BY votes;'
python3 reproduce_selection.py --top 211
```

The [ranking manifest](manifest.json) records the original ranking exports, and the [publication manifest](publication_manifest.json) records upstream export paths and checksums for the training, model, and evaluation files. These manifests retain the original artifact basenames; the [evaluation verification code](../verify_evaluation.py) resolves their current paths.
