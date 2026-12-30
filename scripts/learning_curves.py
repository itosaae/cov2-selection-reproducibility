"""Recompute training-size effects and draw Figure 6 from fold-level measurements."""

import argparse
import json
from pathlib import Path

from affinity import FRACTIONS, SEED, NAMES, encode, read_csv, write_csv, require, run
import numpy as np
from scipy.sparse.csgraph import connected_components
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold, StratifiedKFold

ROOT = Path(__file__).resolve().parents[1]
QC = ROOT / "02-qc-datasets"
EVAL = ROOT / "03-model-evaluation"


def binding_rows():
    records = sorted(
        json.loads((QC / "classification_training.json").read_text()), key=lambda r: r["variant"]
    )
    ids = [r["variant"] for r in records]
    x = encode(ids)
    a = np.array([list(s) for s in ids])
    n, groups = connected_components((a[:, None, :] != a).sum(2) <= 1, directed=False)
    require(n == 423 and len(set(ids)) == len(ids) == 505, "Invalid classification groups")
    rows = []
    for task in range(2):
        y = np.array([r[f"cov{task + 1}_binding"] for r in records])
        require(y.sum() == [248, 241][task] and y[ids.index("KTGVD")] == 0, "Classification labels")
        model = LogisticRegression(solver="liblinear", penalty="l2", max_iter=5000, random_state=SEED)
        grid = {"C": [0.03, 0.1, 0.3, 1.0], "class_weight": [None, "balanced"]}
        for fold, (train, test) in enumerate(
            StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(x, y, groups), 1
        ):
            for f in FRACTIONS:
                rng = np.random.default_rng(SEED + 100000 + 100 * fold + int(f * 1000))
                members = [rng.permutation(train[y[train] == label]) for label in (0, 1)]
                idx = np.sort(np.concatenate([m[: max(4, round(len(m) * f))] for m in members]))
                inner = StratifiedKFold(
                    4, shuffle=True, random_state=SEED + task * 100000 + 1000 + fold * 20 + int(f * 10)
                )
                fit = GridSearchCV(
                    model, grid, scoring="average_precision", cv=inner, error_score="raise"
                ).fit(x[idx], y[idx])
                rows.append(
                    dict(
                        task=f"CoV-{task + 1} binding",
                        model="Additive logistic regression",
                        metric="ROC-AUC",
                        fraction=f,
                        repeat=1,
                        outer_fold=fold,
                        n_train=len(idx),
                        score=roc_auc_score(y[test], fit.predict_proba(x[test])[:, 1]),
                    )
                )
    return rows


def figure(rows, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager

    font = Path("/System/Library/Fonts/Helvetica.ttc")
    if font.exists():
        font_manager.fontManager.addfont(font)
    if "Helvetica" in font_manager.fontManager.get_font_names():
        plt.rcParams["font.family"] = "Helvetica"
    plt.rcParams.update(
        {
            "font.weight": "bold",
            "font.size": 8,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "pdf.fonttype": 42,
        }
    )
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.625))
    fig.subplots_adjust(left=0.053, right=0.985, bottom=0.15, top=0.92, wspace=0.24)
    for i, (task, ax) in enumerate(zip(["CoV-1 binding", "CoV-2 binding", "CoV-2 affinity"], axes)):
        data = [r for r in rows if r["task"] == task and (i != 2 or r["model"] == "RBF-SVR")]
        x, y, err = [[float(r[column]) for r in data] for column in ("training_variants", "mean", "sd")]
        ax.errorbar(
            x,
            y,
            yerr=err,
            fmt="o-",
            ms=2.8,
            color="#595959" if i == 2 else "#298BEC",
            ecolor="#595959",
            capsize=3.5,
            elinewidth=1.1,
            lw=1.5,
        )
        ax.set_title(task.replace("-", "–"), weight="bold", fontsize=10)
        ax.set_xlabel("Training variants", weight="bold", fontsize=11)
        if i == 2:
            ax.set_ylabel(r"RMSE ($\log_{10}(K_D / \mathrm{\mu M})$)", weight="bold", fontsize=11)
            ax.set(
                xlim=(-8, 199),
                xticks=[0, 50, 100, 150],
                ylim=(min(0.175, min(np.subtract(y, err)) - 0.02), max(0.825, max(np.add(y, err)) + 0.02)),
            )
        else:
            ax.axhline(0.5, ls=(0, (3, 4)), lw=0.7, color=".55")
            ax.set_ylabel("ROC–AUC", weight="bold", fontsize=11)
            ax.set(xlim=(-17, 440), xticks=np.arange(0, 401, 100), ylim=(-0.04, 1.04))
    fig.savefig(path, metadata={"CreationDate": None})
    plt.close(fig)


def combine(fold_rows, out, check_binding=False):
    def original(name):
        return [r for r in read_csv(EVAL / name) if r["task"].endswith("binding")]

    raw = original("learning-rows.csv")
    summary = original("learning.csv")
    require(len(raw) == 60 and len(summary) == 12, "Missing binding curves")
    if check_binding:
        for a, b in zip(binding_rows(), raw, strict=True):
            require(all(str(v) == b[k] for k, v in a.items() if k != "score"), "Binding fold mismatch")
            np.testing.assert_allclose(a["score"], float(b["score"]), atol=1e-12, rtol=0)
    for model, label in NAMES.items():
        rows = [
            dict(
                task="CoV-2 affinity",
                model=label,
                metric="RMSE",
                fraction=float(r["fraction"]),
                repeat=1,
                outer_fold=int(r["outer_fold"]),
                n_train=int(r["n_train"]),
                score=float(r["rmse_log10"]),
            )
            for r in fold_rows
            if r["encoding"] == "one_hot" and r["model"] == model
        ]
        raw.extend(rows)
        for f in FRACTIONS:
            group = [r for r in rows if r["fraction"] == f]
            require(len(group) == 5 and {r["outer_fold"] for r in group} == set(range(1, 6)), "Missing fold")
            scores = [r["score"] for r in group]
            summary.append(
                dict(
                    task="CoV-2 affinity",
                    model=label,
                    metric="RMSE",
                    fraction=f,
                    training_variants=np.mean([r["n_train"] for r in group]),
                    mean=np.mean(scores),
                    sd=np.std(scores, ddof=1),
                    n_evaluations=5,
                )
            )
    write_csv(out / "learning-rows.csv", raw)
    write_csv(out / "learning.csv", summary)
    figure(summary, out / "Fig6.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("."))
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    data = json.loads((QC / "affinity_training.json").read_text())
    ids = [r["variant"] for r in data]
    y = np.log10([r["actual_kd_um"] for r in data])
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        run(ids, y, {"one_hot": encode(ids)}, Path(tmp), args.jobs)
        combine(read_csv(Path(tmp) / "fold_metrics.csv"), args.output, True)
