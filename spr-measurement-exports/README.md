# SPR measurement exports

The three ZIP archives contain unchanged Excel workbooks for the 2025 high-throughput surface plasmon resonance (SPR) screen, grouped by assay date. These are available as release assets in this repository.

| Screen plate | Assay date | Download |
| --- | --- | --- |
| 1 | 2025-02-03 | [February 3 exports](https://github.com/itosaae/cov2-selection-reproducibility/releases/download/spr-screen-exports-2025-v1/spr-exports-2025-02-03.zip) |
| 2 | 2025-02-04 | [February 4 exports](https://github.com/itosaae/cov2-selection-reproducibility/releases/download/spr-screen-exports-2025-v1/spr-exports-2025-02-04.zip) |
| 3 | 2025-02-05 | [February 5 exports](https://github.com/itosaae/cov2-selection-reproducibility/releases/download/spr-screen-exports-2025-v1/spr-exports-2025-02-05.zip) |

Each archive contains five Excel workbooks: CoV-1 kinetics, CoV-2 kinetics, capture/immobilization, and the long and 15 s CoV-2 analysis-window exports. The long/short files represent two analysis windows, not independent experiments. Inspect the `Kinetic Snapshot`, `Report Point Analyte`, and `Report Point Immobilization` sheets where present. These spreadsheets contain analysis tables, report points, and embedded plot images; they are **not** instrument-native acquisition files or a complete numerical time series. The later experimental validation of selected variants is not represented by these three plates.

The [export manifest](spr_export_manifest.json) lists each original basename, assay date, workbook type, report sheet, file size and SHA-256 for both the archive and every workbook. The plate/date mapping follows the [processed dataset](../training-datasets/) source mapping. The archives do not alter the workbook contents. If a third-party reader cannot parse the stylesheet on an older export, consult the original workbook in Excel and see the manifest for the verification method used.
