"""Fit the final 228-sequence standardized model and verify or rebuild its outputs."""

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile, ZIP_DEFLATED

from affinity import ALPHABET, SEED, encode, final_search, require, dump, write_csv
from reproduce_selection import DEFAULT_DB, VOTE_SQL, connect, HERE
import joblib
import numpy as np


def train(path):
    records = json.loads(path.read_bytes())
    ids = [r["variant"] for r in records]
    kd = np.array([r["actual_kd_um"] for r in records])
    require(len(ids) == len(set(ids)) == 228 and np.all(np.isfinite(kd) & (kd > 0)), "Bad labels")
    gs = final_search(encode(ids), np.log10(kd))
    return dict(
        pipeline=gs.best_estimator_,
        best_params=gs.best_params_,
        training_variants=ids,
        random_seed=SEED,
        target="actual_KD_uM",
        target_transform="log10",
        target_unit="uM",
        sequence_length=5,
        alphabet=ALPHABET,
    )


def library(model, source):
    with connect(source) as db:
        rows = db.execute(
            f"SELECT variant, ({VOTE_SQL}), stored_selectivity_votes, "
            "predicted_log10_kd_um FROM library_predictions ORDER BY variant"
        ).fetchall()
    keys, votes, prior, saved = zip(*rows)
    require(len(keys) == len(set(keys)) == 72000 and votes == prior, "Classification mismatch")
    pred = model.predict(encode(keys))
    require(np.isfinite(pred).all(), "Invalid predictions")
    retained = sorted((float(y), k, c) for k, y, c in zip(keys, pred, votes) if c >= 4)
    require(len(retained) == 1799 and sum(c == 5 for y, k, c in retained) == 904, "Vote counts")
    out = [
        dict(rank=i, variant=k, selectivity_votes=c, predicted_log10_kd_um=y, predicted_kd_um=10.0**y)
        for i, (y, k, c) in enumerate(retained, 1)
    ]
    return dict(zip(keys, map(float, pred))), out, float(np.max(abs(pred - np.array(saved))))


def write_results(root, source, pred, ranked, fitted):
    models = root / "04-fitted-models"
    lib = root / "05-library-predictions"
    for folder in (lib, models):
        folder.mkdir(parents=True, exist_ok=True)
    target = lib / "selection.sqlite3"
    require(target.resolve() != source.resolve(), "Use a separate output directory")
    with connect(source) as original, sqlite3.connect(target) as new:
        original.backup(new)
        new.execute("PRAGMA foreign_keys=ON")
        new.executemany(
            "UPDATE library_predictions SET predicted_log10_kd_um=? WHERE variant=?",
            ((v, k) for k, v in pred.items()),
        )
        new.execute("DELETE FROM reference_ranking")
        new.executemany(
            "INSERT INTO reference_ranking(rank, variant) VALUES(?,?)",
            ((r["rank"], r["variant"]) for r in ranked),
        )
        require(new.execute("PRAGMA integrity_check").fetchone() == ("ok",), "Integrity check")
        require(new.execute("PRAGMA foreign_key_check").fetchall() == [], "Foreign key check")
    write_csv(lib / "ranked_candidates.csv", ranked)
    meta = json.loads((source.parent / "manifest.json").read_bytes())
    meta["database_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    meta["5_votes_in_top_tenth"] = sum(r["selectivity_votes"] == 5 for r in ranked[: meta["top_tenth_count"]])
    meta["role"] = "Library rankings from standardized affinity regression and reviewed binding labels"
    dump(lib / "manifest.json", meta)
    catalog = json.loads((HERE / "04-fitted-models/model_catalog.json").read_bytes())
    entry = catalog["affinity_regressor"]
    params = fitted["pipeline"].named_steps["model"].get_params()
    buf = BytesIO()
    joblib.dump(fitted, buf, compress=3)
    data = buf.getvalue()
    entry.update(
        estimator_class="SVR",
        preprocessing=["onehot", "StandardScaler"],
        estimator_params=params,
        selected_params=fitted["best_params"],
        sha256=hashlib.sha256(data).hexdigest(),
    )
    dump(models / "model_catalog.json", catalog)
    with (
        ZipFile(HERE / "04-fitted-models/fitted_models.zip") as old,
        ZipFile(models / "fitted_models.zip", "w", ZIP_DEFLATED) as new,
    ):
        for name in old.namelist():
            new.writestr(name, data if name == entry["archive_member"] else old.read(name))
    with ZipFile(models / "fitted_models.zip") as archive:
        reloaded = joblib.load(BytesIO(archive.read(entry["archive_member"])))
    _, again, error = library(reloaded["pipeline"], target)
    require(again == ranked and error == 0.0, "Serialization changed predictions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "training", type=Path, nargs="?", default=HERE / "02-qc-datasets/affinity_training.json"
    )
    parser.add_argument("--database", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output", type=Path, help="Write rebuilt artifacts in a separate working directory")
    args = parser.parse_args()
    fitted = train(args.training)
    pred, ranks, delta = library(fitted["pipeline"], args.database)
    print(fitted["best_params"])
    if args.output:
        require(args.output.resolve() != HERE.resolve(), "Use a separate staging directory")
        write_results(args.output, args.database, pred, ranks, fitted)
        print(json.dumps(ranks[:10], indent=2))
    else:
        print("All 72,000 predictions, maximum absolute log10 difference", delta)
        require(delta < 1e-8, "Predictions differ from the stored snapshot")
        with connect(args.database) as db:
            require(
                [r["variant"] for r in ranks]
                == [v for (v,) in db.execute("SELECT variant FROM reference_ranking ORDER BY rank")],
                "Ranking changed",
            )


if __name__ == "__main__":
    main()
