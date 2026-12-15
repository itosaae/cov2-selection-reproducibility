# SPR measurement exports

These publication copies contain the tabular data available from 15 original high-throughput surface plasmon resonance (SPR) workbooks. Run 01–03 identify the three 384-position sample plates. Each run ID groups records by sample plate.

| Screen run | Download |
| --- | --- |
| Run 01 | [SPR tables: Run 01](spr-screen-run-01.zip) |
| Run 02 | [SPR tables: Run 02](spr-screen-run-02.zip) |
| Run 03 | [SPR tables: Run 03](spr-screen-run-03.zip) |

**Which capture measurements were used?** For Runs 02 and 03 the same samples were measured twice. The immobilization tables report the repeat capture used for quality control. Binding and kinetic tables come from the first acquisition of each plate. Records are linked across acquisitions by plate, ROI and ligand ID. The repeat values describe a separate capture of the same samples and can differ from the levels on the surface used for the binding measurements. Run 01 uses a single acquisition. The three plates represent 1,152 sample positions in total.

Each ZIP contains five groups of UTF-8 tab-separated tables: CoV-1 kinetics, CoV-2 kinetics, capture/immobilization, and long- and short-window CoV-2 analysis exports. The two windows are not independent experiments. Where available, refer to the `kinetic-snapshot.tsv`, `report-point-analyte.tsv`, and `report-point-immobilization.tsv` tables. Exported tables retain worksheet row and column order; blank cells are empty and numeric values retain the original stored precision. Spreadsheet formulas are not distributed; available saved results were exported as values.

The TSV copies exclude exact run dates, operator names, local file paths, and workbook metadata. Header-only worksheets and kinetic-matching tables containing only placeholder fit values are omitted from the TSV archives.

For the TSV copies, embedded images and chart objects are not included; report points are not a complete numerical time series. These files do not include instrument-native acquisitions or later experimental validation of the selected variants.

The [manifest](spr_export_manifest.json) records archive checksums, source worksheet titles and table dimensions, and counts of the numeric cells checked against the originals. The [processed training datasets](../training-datasets/README.md) are separate from these measurement tables and do not contain a per-variant pointer to a raw workbook.

## Excel measurement workbooks

Anonymized copies of the 15 source Excel exports are also available in this directory. The worksheet tables and stored measurement values are preserved. Operator names and author metadata were removed, and embedded images and charts were omitted because they can contain identifying labels. File names use run IDs. The manifest lists each workbook and its SHA-256 digest.
