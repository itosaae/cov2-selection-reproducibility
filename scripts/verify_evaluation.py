"""Recompute the headline held-out metrics and audit publication checksums."""

import csv
from itertools import combinations
import hashlib
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import average_precision_score, matthews_corrcoef, roc_auc_score, root_mean_squared_error

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = {
    "selection.sqlite3": "05-library-predictions",
    "manifest.json": "05-library-predictions",
    "publication_manifest.json": "05-library-predictions",
    "affinity_training.json": "02-qc-datasets",
    "classification_training.json": "02-qc-datasets",
    "fitted_models.zip": "04-fitted-models",
    "model_catalog.json": "04-fitted-models",
    "affinity_oof.json": "03-model-evaluation",
    "classification_oof.json": "03-model-evaluation",
    "evaluation_metrics.json": "03-model-evaluation",
}


def artifact_path(name):
    return ROOT / ARTIFACTS[name] / name


def load(name):
    return json.loads(artifact_path(name).read_text(encoding="utf-8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_benchmark(learning, predictions, metrics):
    from tempfile import TemporaryDirectory
    from affinity import read_csv, scores, NAMES, GRIDS, DIMS, FRACTIONS
    from rebuild_affinity import validate, EVAL, ARCHIVE

    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with ZipFile(EVAL / ARCHIVE) as archive:
            archive.extractall(root)
        check(
            (root / "benchmark.py").read_bytes() == Path(__file__).with_name("affinity.py").read_bytes(),
            "Regression source mismatch",
        )
        for file, source in [
            ("encoding-affinity-metrics.csv", "regression_metrics.csv"),
            ("encoding-comparison-methods.md", "Methods.md"),
        ]:
            check((root / source).read_bytes() == (EVAL / file).read_bytes(), file)
        for p in (root / "figures").glob("CoVFab_affinity_*"):
            check(p.read_bytes() == (EVAL / p.name).read_bytes(), p.name)
        ids, y, _ = validate(root)
        fold = {r["variant"]: r["outer_fold"] for r in predictions}
        results = root / "results"
        manifest = json.loads((results / "manifest.json").read_bytes())
        check(
            manifest["grids"] == GRIDS and manifest["feature_dimensions"] == DIMS, "Benchmark configuration"
        )
        for name, digest in manifest["inputs"].items():
            check(hashlib.sha256((root / "inputs" / name).read_bytes()).hexdigest() == digest, name)
        summary = read_csv(results / "summary.csv")
        check(len(summary) == 11, "Expected 11 regression conditions")
        check(
            {(r["encoding"], r["model"]) for r in summary}
            == {(e, m) for e in DIMS for m in GRIDS if e == "one_hot" or m in ("ridge", "rbf_svr")},
            "Missing fits",
        )
        table = {(r["encoding"], r["model"]): r for r in read_csv(root / "regression_metrics.csv")}
        check(len(table) == 8, "Incomplete encoding comparison")
        for row in summary:
            enc, model = row["encoding"], row["model"]
            family = results / f"{enc}_{model}"
            pred = read_csv(family / "predictions.csv")
            check(
                ids == [r["variant"] for r in pred]
                and all(int(r["outer_fold"]) == fold[r["variant"]] for r in pred),
                "Held-out coverage",
            )
            p = np.array([float(r["predicted_log10_kd_um"]) for r in pred])
            check(np.isfinite(p).all(), "Non-finite predictions")
            np.testing.assert_allclose(y, [float(r["actual_log10_kd_um"]) for r in pred], atol=1e-12, rtol=0)
            for k, value in scores(y, p).items():
                np.testing.assert_allclose(value, float(row[k + "_pooled"]), atol=1e-12, rtol=0)
                if model in ("ridge", "rbf_svr") and k in ("spearman", "rmse_log10"):
                    np.testing.assert_allclose(
                        value, float(table[enc, model][k + "_pooled"]), atol=1e-12, rtol=0
                    )
                if (enc, model) == ("one_hot", "rbf_svr"):
                    np.testing.assert_allclose(value, metrics["affinity_pooled_oof"][k], atol=1e-12, rtol=0)
            check(int(row["within_2fold_count"]) == int((abs(p - y) <= np.log10(2)).sum()), "Twofold count")
            if (enc, model) == ("one_hot", "rbf_svr"):
                lookup = {r["variant"]: r["predicted_log10_kd_um"] for r in predictions}
                np.testing.assert_array_equal(p, [lookup[s] for s in ids])
            if enc != "one_hot":
                continue
            curve = [r for r in learning if r["model"] == NAMES[model]]
            check(
                len(curve) == 30 and set(float(r["fraction"]) for r in curve) == set(FRACTIONS),
                "Curve coverage",
            )
            for r in curve:
                idx = [i for i, s in enumerate(ids) if fold[s] == int(r["outer_fold"])]
                check(int(r["n_train"]) == round((len(y) - len(idx)) * float(r["fraction"])), "Training size")
                if float(r["fraction"]) == 1:
                    np.testing.assert_allclose(
                        root_mean_squared_error(y[idx], p[idx]), float(r["score"]), atol=1e-12, rtol=0
                    )


def main():
    manifest = load("publication_manifest.json")
    ARTIFACTS.update(
        {name: str(Path(path).parent) for name, path in manifest.get("artifact_paths", {}).items()}
    )
    original = load("manifest.json")
    digests = {
        "selection.sqlite3": original["database_sha256"],
        "affinity_training.json": original["affinity_training"]["sha256"],
        **manifest["artifacts_sha256"],
    }
    for name, digest in digests.items():
        check(
            hashlib.sha256(artifact_path(name).read_bytes()).hexdigest() == digest,
            f"{name}: checksum mismatch",
        )
    catalog = load("model_catalog.json")
    with ZipFile(artifact_path("fitted_models.zip")) as archive:
        entries = catalog["classifiers"] + [catalog["affinity_regressor"]]
        check(len(entries) == 11 and len(archive.namelist()) == 11, "Expected eleven saved models")
        for entry in entries:
            member = entry["archive_member"]
            check(
                hashlib.sha256(archive.read(member)).hexdigest() == entry["sha256"],
                f"{member}: checksum mismatch",
            )

    def audit_groups(mapping, n):
        check(len(mapping) == n and set(mapping.values()) == set(range(1, 6)), "Invalid folds")
        for a, b in combinations(mapping, 2):
            if sum(i != j for i, j in zip(a, b)) <= 1:
                check(mapping[a] == mapping[b], "Close sequences cross outer folds")

    with (ROOT / "03-model-evaluation/classification-outer-folds.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    folds = {f"Co{i}_binding": {r["variant"]: int(r[f"cov{i}_fold"]) for r in rows} for i in (1, 2)}
    for mapping in folds.values():
        audit_groups(mapping, 505)
    for k in (1,):
        audit_groups(
            {r["variant"]: r["outer_fold"] for r in load("affinity_oof.json") if r["repeat"] == k}, 228
        )
    oof = load("classification_oof.json")
    train = {r["variant"]: r for r in load("classification_training.json")}
    metrics = load("evaluation_metrics.json")
    check(len(train) == 505 and len(oof) == 5050, "Unexpected classification cohort size")
    label_keys = {"Co1_binding": "cov1_binding", "Co2_binding": "cov2_binding"}
    classifier_metrics = []
    for entry in metrics["classification_pooled_oof"]:
        target, family = entry["target"], entry["model"]
        records = [r for r in oof if r["target"] == target and r["model"] == family]
        check(
            len(records) == 505 and {r["variant"] for r in records} == train.keys(), "Incomplete OOF coverage"
        )
        y = [r["actual"] for r in records]
        check(
            y == [train[r["variant"]][label_keys[target]] for r in records], "OOF labels differ from training"
        )
        p = [r["oof_probability"] for r in records]
        decisions = [r["oof_decision"] for r in records]
        by_variant = folds[target]
        cuts = {f: set() for f in range(1, 6)}
        for r in records:
            cuts[by_variant[r["variant"]]].add(r["threshold_train_oof"])
        check(all(len(v) == 1 for v in cuts.values()), "Expected one cutoff per fold")
        threshold = median(next(iter(v)) for v in cuts.values())
        final = next(r for r in catalog["classifiers"] if r["target"] == target and r["model"] == family)
        check(np.isclose(threshold, final["decision_threshold"], atol=1e-12, rtol=0), "Final cutoff differs")
        recalculated = {
            "roc_auc": roc_auc_score(y, p),
            "average_precision": average_precision_score(y, p),
            "mcc": matthews_corrcoef(y, decisions),
        }
        for name, value in recalculated.items():
            check(np.isclose(value, entry[name], atol=1e-12, rtol=0), f"{target}/{family}: {name} differs")
        classifier_metrics.append({"target": target, "model": family, **recalculated})

    affinity = {r["variant"]: r["actual_kd_um"] for r in load("affinity_training.json")}
    predictions = load("affinity_oof.json")
    check(len(affinity) == len(predictions) == 228, "Unexpected affinity cohort size")
    check({r["repeat"] for r in predictions} == {1}, "Unexpected repeat IDs")
    by_variant = {r["variant"]: r["predicted_log10_kd_um"] for r in predictions}
    check(by_variant.keys() == affinity.keys(), "Incomplete held-out predictions")
    y = np.log10(list(affinity.values()))
    pred = np.array([by_variant[v] for v in affinity])
    with (ROOT / "03-model-evaluation/learning-rows.csv").open() as f:
        learning = list(csv.DictReader(f))
    check(
        len(learning)
        == len({(r["task"], r["model"], r["fraction"], r["outer_fold"]) for r in learning})
        == 210
        and all(r["repeat"] == "1" for r in learning),
        "Unexpected learning curve folds",
    )
    check_benchmark(learning, predictions, metrics)
    reported = metrics["affinity_pooled_oof"]
    regression_metrics = {
        "rmse_log10": root_mean_squared_error(y, pred),
        "spearman": spearmanr(y, pred).statistic,
    }
    for name, value in regression_metrics.items():
        check(np.isclose(value, reported[name], atol=1e-12, rtol=0), f"Affinity: {name} differs")
    print(json.dumps({"classification": classifier_metrics, "affinity": regression_metrics}, indent=2))


if __name__ == "__main__":
    main()
