"""Recompute the headline held-out metrics and audit publication checksums."""

from collections import Counter
import hashlib
import json
from pathlib import Path
from statistics import median
from zipfile import ZipFile

import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import average_precision_score, matthews_corrcoef, roc_auc_score, root_mean_squared_error

ROOT = Path(__file__).resolve().parent
ARTIFACTS = {
    "selection.sqlite3": "library-predictions-and-selection",
    "manifest.json": "library-predictions-and-selection",
    "publication_manifest.json": "library-predictions-and-selection",
    "affinity_training.json": "training-datasets",
    "classification_training.json": "training-datasets",
    "fitted_models.zip": "fitted-models",
    "model_catalog.json": "fitted-models",
    "affinity_oof.json": "held-out-model-evaluation",
    "classification_oof.json": "held-out-model-evaluation",
    "evaluation_metrics.json": "held-out-model-evaluation",
}


def artifact_path(name):
    return ROOT / ARTIFACTS[name] / name


def load(name):
    return json.loads(artifact_path(name).read_text(encoding="utf-8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    manifest = load("publication_manifest.json")
    ARTIFACTS.update({name: str(Path(path).parent) for name, path in manifest.get("artifact_paths", {}).items()})
    original = load("manifest.json")
    digests = {"selection.sqlite3": original["database_sha256"],
               "affinity_training.json": original["affinity_training"]["sha256"],
               **manifest["artifacts_sha256"]}
    for name, digest in digests.items():
        check(hashlib.sha256(artifact_path(name).read_bytes()).hexdigest() == digest, f"{name}: checksum mismatch")
    catalog = load("model_catalog.json")
    with ZipFile(artifact_path("fitted_models.zip")) as archive:
        entries = catalog["classifiers"] + [catalog["affinity_regressor"]]
        check(len(entries) == 11 and len(archive.namelist()) == 11, "Expected eleven saved models")
        for entry in entries:
            member = entry["archive_member"]
            check(hashlib.sha256(archive.read(member)).hexdigest() == entry["sha256"], f"{member}: checksum mismatch")

    oof = load("classification_oof.json")
    train = {r["variant"]: r for r in load("classification_training.json")}
    metrics = load("evaluation_metrics.json")
    check(len(train) == 505 and len(oof) == 5050, "Unexpected classification cohort size")
    label_keys = {"Co1_binding": "cov1_binding", "Co2_binding": "cov2_binding"}
    classifier_metrics = []
    for entry in metrics["classification_pooled_oof"]:
        target, family = entry["target"], entry["model"]
        records = [r for r in oof if r["target"] == target and r["model"] == family]
        check(len(records) == 505 and {r["variant"] for r in records} == train.keys(), "Incomplete OOF coverage")
        y = [r["actual"] for r in records]
        check(y == [train[r["variant"]][label_keys[target]] for r in records], "OOF labels differ from training")
        p = [r["oof_probability"] for r in records]
        decisions = [r["oof_decision"] for r in records]
        cuts = Counter(r["threshold_train_oof"] for r in records)
        check(all(n % 101 == 0 for n in cuts.values()), "Unexpected fold threshold multiplicities")
        threshold = median(v for v, n in cuts.items() for _ in range(n // 101))
        final = next(r for r in catalog["classifiers"] if r["target"] == target and r["model"] == family)
        check(np.isclose(threshold, final["decision_threshold"], atol=1e-12, rtol=0), "Final cutoff differs")
        recalculated = {"roc_auc": roc_auc_score(y, p), "average_precision": average_precision_score(y, p),
                        "mcc": matthews_corrcoef(y, decisions)}
        for name, value in recalculated.items():
            check(np.isclose(value, entry[name], atol=1e-12, rtol=0), f"{target}/{family}: {name} differs")
        classifier_metrics.append({"target": target, "model": family, **recalculated})

    affinity = {r["variant"]: r["actual_kd_um"] for r in load("affinity_training.json")}
    predictions = load("affinity_oof.json")
    check(len(affinity) == 228 and len(predictions) == 1140, "Unexpected affinity cohort size")
    check({r["repeat"] for r in predictions} == set(range(1, 6)), "Unexpected repeat IDs")
    repeats = []
    for i in range(1, 6):
        rows = [r for r in predictions if r["repeat"] == i]
        by_variant = {r["variant"]: r["predicted_log10_kd_um"] for r in rows}
        check(len(rows) == 228 and by_variant.keys() == affinity.keys(), "Incomplete held-out predictions")
        repeats.append([by_variant[v] for v in affinity])
    y = np.log10(list(affinity.values()))
    pred = np.mean(repeats, axis=0)
    reported = metrics["affinity_pooled_oof"]
    regression_metrics = {"rmse_log10": root_mean_squared_error(y, pred), "spearman": spearmanr(y, pred).statistic}
    for name, value in regression_metrics.items():
        check(np.isclose(value, reported[name], atol=1e-12, rtol=0), f"Affinity: {name} differs")
    print(json.dumps({"classification": classifier_metrics, "affinity": regression_metrics}, indent=2))


if __name__ == "__main__":
    main()
