"""Shared regression code for the four encodings, five models and learning curves."""

import os

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr
from scipy.sparse.csgraph import connected_components
from sklearn.model_selection import GroupKFold, KFold, GridSearchCV, RepeatedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.linear_model import Ridge, ElasticNet
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from joblib import Parallel, delayed
from threadpoolctl import threadpool_limits

SEED = 20260821
ALPHABET = "ACDEFGHIKLMNPQRSTVWY"
DIMS = dict(one_hot=100, blosum62=100, igt5_mut5_flat=5120, esm2_8m=1600)
GRIDS = {
    "rbf_svr": dict(C=[1, 3, 10], epsilon=[0.05, 0.1], gamma=["scale", 1e-5, 1e-4, 1e-3, 0.01, 0.03, 0.1]),
    "ridge": dict(alpha=[0.01, 0.1, 1, 10, 100, 1000]),
    "elastic_net": dict(alpha=[0.001, 0.01, 0.1, 1], l1_ratio=[0.1, 0.5, 0.9]),
    "extra_trees": dict(max_features=[0.3, 0.6, 1.0], min_samples_leaf=[1, 2, 5], max_depth=[None, 8]),
    "hist_gradient_boosting": dict(
        learning_rate=[0.03, 0.08],
        max_leaf_nodes=[7, 15],
        min_samples_leaf=[10, 20],
        l2_regularization=[0, 1],
    ),
}
FRACTIONS = (0.1, 0.2, 0.4, 0.6, 0.8, 1.0)
NAMES = dict(
    rbf_svr="RBF-SVR",
    ridge="Ridge",
    elastic_net="Elastic Net",
    extra_trees="Extra Trees",
    hist_gradient_boosting="Histogram Gradient Boosting",
)


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def encode(ids):
    require(all(len(s) == 5 and set(s).issubset(ALPHABET) for s in ids), "Invalid IDs")
    return np.eye(20)[[[ALPHABET.index(c) for c in s] for s in ids]].reshape(len(ids), 100)


def read_inputs(path):
    rows = read_csv(path / "affinity_labels.csv")
    ids = [r["variant"] for r in rows]
    kd = np.array([float(r["actual_KD_uM"]) for r in rows])
    require(len(set(ids)) == len(ids) == 228 and np.all(np.isfinite(kd) & (kd > 0)), "Bad labels")
    with np.load(path / "affinity_features.npz", allow_pickle=False) as data:
        require(ids == data["variant"].tolist(), "Order mismatch")
        np.testing.assert_array_equal(kd, data["actual_KD_uM"])
        x = {k: np.asarray(data[k], dtype=np.float64) for k in DIMS}
    for key, dim in DIMS.items():
        v = x[key]
        require(
            v.shape == (228, dim) and np.isfinite(v).all() and (np.linalg.norm(v, axis=1) > 0).all(),
            f"Invalid {key}",
        )
    np.testing.assert_array_equal(encode(ids), x["one_hot"])
    return ids, np.log10(kd), x


def outer_folds(ids):
    seq = np.array([list(k) for k in ids])
    n, groups = connected_components((seq[:, None, :] != seq[None, :, :]).sum(2) <= 1, directed=False)
    require(n == 203, "Unexpected sequence groups")
    folds = list(GroupKFold(5, shuffle=True, random_state=SEED).split(seq, groups=groups))
    require([len(te) for _, te in folds] == [46, 46, 47, 44, 45], "Unexpected test counts")
    for tr, te in folds:
        require(set(groups[tr]).isdisjoint(groups[te]), "Cross-fold leakage")
    return folds


def estimator(name, seed):
    models = {
        "rbf_svr": SVR(kernel="rbf"),
        "ridge": Ridge(),
        "elastic_net": ElasticNet(max_iter=100000, tol=5e-5, random_state=seed),
        "extra_trees": ExtraTreesRegressor(n_estimators=150, random_state=seed, n_jobs=1),
        "hist_gradient_boosting": HistGradientBoostingRegressor(random_state=seed, max_iter=100),
    }
    return Pipeline([("scaler", StandardScaler()), ("model", models[name])])


def choose(name, seed, inner, matrix, target):
    grid = {"model__" + key: v for key, v in GRIDS[name].items()}
    gs = GridSearchCV(
        estimator(name, seed),
        grid,
        cv=inner,
        scoring="neg_root_mean_squared_error",
        error_score="raise",
        refit=True,
        n_jobs=1,
    ).fit(matrix, target)
    scaler = gs.best_estimator_.named_steps["scaler"]
    require(int(scaler.n_samples_seen_) == len(target), "Incorrect scaler support")
    np.testing.assert_allclose(scaler.mean_, matrix.mean(0, dtype=np.float64), rtol=1e-8, atol=1e-10)
    return gs


def final_search(x, y):
    inner = RepeatedKFold(n_splits=5, n_repeats=3, random_state=SEED + 5000)
    return choose("rbf_svr", SEED, inner, x, y)


def scores(y, p):
    diff = p - y
    constant = np.ptp(p) == 0 or np.ptp(y) == 0
    return dict(
        rmse_log10=float(np.sqrt(np.mean(diff**2))),
        mae_log10=float(np.mean(np.abs(diff))),
        r2_log10=float(1 - np.sum(diff**2) / np.sum((y - y.mean()) ** 2)) if np.ptp(y) else None,
        pearson_log10=None if constant else float(np.corrcoef(y, p)[0, 1]),
        spearman=None if constant else float(spearmanr(y, p).statistic),
        bias_log10=float(np.mean(diff)),
        within_2fold=float(np.mean(abs(diff) <= np.log10(2))),
        median_fold_error=float(np.median(10.0 ** abs(diff))),
    )


def evaluate(enc, name, x, y, f, tr, te):
    seed = SEED + f
    order = np.random.default_rng(SEED + 5000 + f).permutation(tr)
    records = []
    with threadpool_limits(limits=1):
        for fraction in FRACTIONS if enc == "one_hot" else (1.0,):
            train = np.sort(order[: round(fraction * len(tr))])
            if fraction == 1:
                np.testing.assert_array_equal(tr, train)
            inner = KFold(4, shuffle=True, random_state=seed)
            fit = choose(name, seed, inner, x[train], y[train])
            pred = fit.predict(x[te]).astype(float)
            require(np.isfinite(pred).all(), "Invalid prediction")
            records.append(
                dict(
                    encoding=enc,
                    model=name,
                    repeat=1,
                    outer_fold=f,
                    fraction=fraction,
                    n_train=len(train),
                    n_test=len(te),
                    inner_rmse_log10=float(-fit.best_score_),
                    best_params=json.dumps(fit.best_params_, sort_keys=True),
                    **scores(y[te], pred),
                )
            )
    return te, pred, records


def run(ids, y, matrices, output, jobs):
    folds = outer_folds(ids)
    conditions = [
        (enc, m) for enc in matrices for m in GRIDS if enc == "one_hot" or m in ("rbf_svr", "ridge")
    ]
    tasks = [(enc, m, f, tr, te) for enc, m in conditions for f, (tr, te) in enumerate(folds, 1)]
    result = Parallel(n_jobs=jobs, verbose=5)(
        delayed(evaluate)(enc, m, matrices[enc], y, f, tr, te) for enc, m, f, tr, te in tasks
    )
    metrics = []
    all_records = []
    for pos, (enc, m) in enumerate(conditions):
        folder = output / f"{enc}_{m}"
        folder.mkdir(parents=True, exist_ok=True)
        full = []
        p = np.full(len(y), np.nan)
        assigned = np.zeros(len(y), dtype=int)
        for f, (test, v, records) in enumerate(result[pos * 5 : pos * 5 + 5], 1):
            require(np.isnan(p[test]).all(), "Repeated prediction")
            p[test] = v
            assigned[test] = f
            full.append(records[-1])
            all_records.extend(records)
        require(np.isfinite(p).all() and (assigned > 0).all(), "Missing predictions")
        rows = [
            dict(
                variant=k,
                repeat=1,
                outer_fold=int(assigned[i]),
                actual_log10_kd_um=y[i],
                predicted_log10_kd_um=p[i],
            )
            for i, k in enumerate(ids)
        ]
        write_csv(folder / "predictions.csv", rows)
        write_csv(folder / "fold_settings.csv", full)
        out = dict(encoding=enc, model=m, n=len(y))
        for metric, value in scores(y, p).items():
            out[metric + "_pooled"] = value
            vals = [r[metric] for r in full if r[metric] is not None]
            out[metric + "_mean"] = float(np.mean(vals)) if vals else None
            out[metric + "_sd"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else None
            if metric == "spearman":
                out["spearman_defined_folds"] = len(vals)
        out["within_2fold_count"] = int((abs(p - y) <= np.log10(2)).sum())
        dump(folder / "summary.json", out)
        metrics.append(out)
    write_csv(output / "fold_metrics.csv", all_records)
    write_csv(output / "summary.csv", metrics)
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=Path("inputs"))
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--check-inputs", action="store_true")
    opts = parser.parse_args()
    data = read_inputs(opts.inputs)
    outer_folds(data[0])
    if not opts.check_inputs:
        run(*data, opts.output, opts.jobs)
        hashes = {
            k: hashlib.sha256((opts.inputs / k).read_bytes()).hexdigest()
            for k in ("affinity_labels.csv", "affinity_features.npz")
        }
        dump(
            opts.output / "manifest.json",
            dict(
                n=228,
                seed=SEED,
                groups=203,
                outer_folds=5,
                inner_folds=4,
                repeats=1,
                grids=GRIDS,
                alphabet=ALPHABET,
                scaler="StandardScaler",
                feature_dimensions=DIMS,
                inputs=hashes,
            ),
        )


if __name__ == "__main__":
    main()
