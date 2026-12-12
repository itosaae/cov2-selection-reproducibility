"""Refit the ten final classifiers from the published settings and processed labels."""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures
from sklearn.svm import SVC
from xgboost import XGBClassifier

from reproduce_selection import FAMILIES, connect

ROOT = Path(__file__).resolve().parent
MODELS = {
    "additive_logistic": LogisticRegression,
    "pairwise_logistic": LogisticRegression,
    "extra_trees": ExtraTreesClassifier,
    "xgboost": XGBClassifier,
    "rbf_svm": SVC,
}
TARGETS = {"Co1_binding": ("cov1_binding", "co1"), "Co2_binding": ("cov2_binding", "co2")}
ALPHABET = "ACDEFGHIKLMNPQRSTVWY"


def sequence_matrix(variants):
    if any(len(v) != 5 or not set(v).issubset(ALPHABET) for v in variants):
        raise ValueError("Each variant must be five standard amino-acid letters.")
    return np.asarray([list(v) for v in variants], dtype="U1")


def pipeline(entry):
    family = entry["model"]
    steps = [("onehot", OneHotEncoder(categories=[list(ALPHABET)] * 5,
                                       handle_unknown="ignore", dtype=np.float64,
                                       sparse_output=True))]
    if family == "pairwise_logistic":
        steps.append(("pairwise", PolynomialFeatures(degree=2, interaction_only=True, include_bias=False)))
    return Pipeline(steps + [("model", MODELS[family](**entry["estimator_params"]))])


def audit(root):
    labels = json.loads((root / "training-datasets/classification_training.json").read_text(encoding="utf-8"))
    models = json.loads((root / "fitted-models/model_catalog.json").read_text(encoding="utf-8"))["classifiers"]
    variants = [row["variant"] for row in labels]
    if len(variants) != 505 or len(set(variants)) != 505:
        raise ValueError("Expected 505 unique classification variants.")
    if {(m["target"], m["model"]) for m in models} != set(
        (target, family) for target in TARGETS for family in FAMILIES
    ) or len(models) != 10:
        raise ValueError("Expected all ten final classifier settings.")

    names = [TARGETS[m["target"]][1] + "_" + m["model"] for m in models]
    with connect(root / "library-predictions-and-selection/selection.sqlite3") as db:
        rows = db.execute(f"SELECT variant, {', '.join(names)} FROM library_predictions ORDER BY variant").fetchall()
    x_train = sequence_matrix(variants)
    x_library = sequence_matrix([row[0] for row in rows])
    actual = np.array([row[1:] for row in rows], dtype=int)
    mismatches = 0
    for i, entry in enumerate(models):
        label_key, _ = TARGETS[entry["target"]]
        y = np.array([row[label_key] for row in labels], dtype=int)
        fitted = pipeline(entry).fit(x_train, y)
        probability = fitted.predict_proba(x_library)[:, 1]
        prediction = probability >= entry["decision_threshold"]
        n = int(np.count_nonzero(prediction != actual[:, i]))
        mismatches += n
        print(json.dumps({"target": entry["target"], "model": entry["model"], "variants_checked": len(rows),
                          "binary_decision_mismatches": n}), flush=True)
    if mismatches:
        raise SystemExit(f"{mismatches} refitted decisions differ from the stored snapshot.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    audit(parser.parse_args().repo_root)
