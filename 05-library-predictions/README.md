# Table 3. Candidates ranked by predicted SARS-CoV-2 affinity

The table reports the [standardized reanalysis](../README.md#analysis-version). Open [ranked_candidates.csv](ranked_candidates.csv) to see all 1,799 candidates in rank order. Each row lists the CDR-L1 sequence, the number of selectivity votes (out of five), and the predicted SARS-CoV-2 affinity as both log₁₀(Kᴅ/µM) and Kᴅ in µM.

Each classifier family contributed one vote when its two classifiers predicted binding to SARS-CoV-2 and no binding to SARS-CoV-1. Of 72,000 variants, 1,799 received at least four votes. These were ranked by increasing predicted log₁₀(Kᴅ/µM), with ties resolved by alphabetical sequence order. The table reports the back-transformed predictions in µM.

| Rank | CDR-L1 variant | Selectivity votes | Predicted SARS-CoV-2 Kᴅ (µM) |
| ---: | --- | ---: | ---: |
| 1 | DLAIV | 5/5 | 1.73538 |
| 2 | SLAIF | 4/5 | 1.78417 |
| 3 | ELAIV | 4/5 | 1.82441 |
| 4 | ELAFV | 5/5 | 1.90935 |
| 5 | ELSIS | 4/5 | 1.91509 |
| 6 | FDAAF | 4/5 | 2.15330 |
| 7 | DLRLF | 4/5 | 2.16659 |
| 8 | ELAVV | 5/5 | 2.22328 |
| 9 | DLASV | 5/5 | 2.24037 |
| 10 | DLAFE | 4/5 | 2.26379 |

Of the 1,799 candidates, 904 had five votes and 895 had four. The first 180 candidates included 53 with five votes and 127 with four. Two of those 180 were present in the training data.

Fourteen of the 1,799 retained variants appeared in at least one training dataset. All ten variants listed above were absent from both training datasets.

The [SQLite database](selection.sqlite3) contains the ten classifier decisions and predicted affinity for every sequence in the `library_predictions` table. The `reference_ranking` table records the ranks of all 1,799 retained variants. The [selection manifest](manifest.json) contains the expected counts and database checksum.

From the [repository root](../README.md), run `python3 scripts/reproduce_selection.py --top 10` to recalculate the votes, verify the full ranking and print the first ten rows.
