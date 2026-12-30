"""Rebuild held-out predictions, curves, contributions, figures and the standalone archive."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from affinity import read_inputs, read_csv, require, scores, dump, outer_folds
from learning_curves import QC, EVAL, combine
import numpy as np

ARCHIVE = "CoVFab_encoding_comparison.zip"


def validate(root):
    ids, y, features = read_inputs(root / "inputs")
    rows = json.loads((QC / "affinity_training.json").read_bytes())
    require(ids == [r["variant"] for r in rows], "Regression ID order mismatch")
    np.testing.assert_array_equal(y, np.log10([r["actual_kd_um"] for r in rows]))
    cls = {r["variant"] for r in json.loads((QC / "classification_training.json").read_bytes())}
    require(
        len(cls) == 505
        and len(cls.intersection(ids)) == 219
        and set(ids) - cls == set("ELSAS ENTAS ERSVG ESRAS FNNIF GAYVL NYGIS NYWVV YEYLT".split()),
        "Cohort mismatch",
    )
    fold = {ids[i]: f for f, (_, test) in enumerate(outer_folds(ids), 1) for i in test}
    reference = json.loads((EVAL / "affinity_oof.json").read_bytes())
    require(
        len(reference) == 228 and fold == {r["variant"]: r["outer_fold"] for r in reference},
        "Fold assignment mismatch",
    )
    return ids, y, reference


def package(root, path):
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        for p in sorted(root.rglob("*")):
            rel = p.relative_to(root)
            if p.is_file() and not any(k.startswith(".") or k == "__pycache__" for k in rel.parts):
                archive.write(p, rel.as_posix())


def export(root, out):
    ids, y, reference = validate(root)
    rows = read_csv(root / "results/one_hot_rbf_svr/predictions.csv")
    require([r["variant"] for r in rows] == ids, "Unexpected prediction order")
    pred = {r["variant"]: float(r["predicted_log10_kd_um"]) for r in rows}
    for r in reference:
        r["predicted_log10_kd_um"] = pred[r["variant"]]
    out.mkdir(parents=True, exist_ok=True)
    dump(out / "affinity_oof.json", reference)
    metrics = json.loads((EVAL / "evaluation_metrics.json").read_bytes())
    values = np.array(list(pred.values()))
    metrics["affinity_pooled_oof"] = dict(
        n=len(y),
        **scores(y, values),
        within_2fold_count=int(np.count_nonzero(abs(y - values) <= np.log10(2))),
    )
    dump(out / "evaluation_metrics.json", metrics)
    combine(read_csv(root / "results/fold_metrics.csv"), out)
    shutil.copyfile(root / "regression_metrics.csv", out / "encoding-affinity-metrics.csv")
    for p in (root / "figures").glob("CoVFab_affinity_*"):
        shutil.copyfile(p, out / p.name)
    package(root, out / ARCHIVE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("recomputed-affinity"))
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    require(args.output.resolve() != EVAL.resolve(), "Use a separate output directory")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        with ZipFile(EVAL / ARCHIVE) as z:
            z.extractall(root)
        validate(root)
        shutil.copyfile(Path(__file__).with_name("affinity.py"), root / "benchmark.py")
        shutil.rmtree(root / "results")
        for p in (root / "figures").glob("CoVFab_affinity_*"):
            p.unlink()
        (root / "regression_metrics.csv").unlink()
        for command in (
            ["benchmark.py", "--jobs", str(args.jobs)],
            ["summarize.py"],
            ["position_contributions.py"],
            ["figures.py"],
        ):
            subprocess.run([sys.executable, *command], check=True, cwd=root)
        export(root, args.output)


if __name__ == "__main__":
    main()
