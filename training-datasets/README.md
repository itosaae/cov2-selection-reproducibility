# Processed training datasets

All `variant` fields are ordered five-residue antibody CDR-L1 identifiers in original training row order. The same identifier joins the model artifacts, held-out predictions, and library predictions where a record is shared.

| File | Meaning |
| --- | --- |
| [classification_training.json](classification_training.json) | 505 variants from the immobilization-above-350-RU cohort. `cov1_binding` and `cov2_binding` are processed labels (1 = positive, 0 = negative under the label policy); `cov2_label_basis` distinguishes `measured_kd`, `response_only`, and `no_positive_evidence`. |
| [affinity_training.json](affinity_training.json) | 228 variants with measured CoV-2 K_D in µM (`actual_kd_um`). No imputed affinities or CoV-1 K_D values are included. |

The CoV-1 label comes from the maximum-immobilization source row for a variant under the historical label policy. CoV-2 response-only positives have response evidence from wells excluded from affinity training; no K_D was imputed for them. A negative classification label is not a quantitative affinity.

The source [SPR measurement exports](../spr-measurement-exports/) are organized by run date and kept separate from these processed records. The processed JSONs do not carry a per-variant raw workbook pointer. The [publication manifest](../library-predictions-and-selection/publication_manifest.json) records the upstream export paths and checksums.
