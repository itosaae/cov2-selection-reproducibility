"""Reproduce the standardized reanalysis ranking from the frozen classifier and affinity predictions."""

import argparse
import json
import math
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DEFAULT_DB = HERE / "05-library-predictions" / "selection.sqlite3"
FAMILIES = ("additive_logistic", "pairwise_logistic", "extra_trees", "xgboost", "rbf_svm")
VOTE_SQL = " + ".join(f"(co2_{m} = 1 AND co1_{m} = 0)" for m in FAMILIES)


def connect(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def reproduce(path=DEFAULT_DB):
    manifest = json.loads(Path(path).with_name("manifest.json").read_text())
    with connect(path) as db:
        count, distinct, same_votes = db.execute(f"""
            SELECT COUNT(*), COUNT(DISTINCT variant),
                   SUM((({VOTE_SQL}) = stored_selectivity_votes))
            FROM library_predictions
        """).fetchone()
        if (count, distinct, same_votes) != (72000, 72000, 72000):
            raise ValueError(f"Unexpected library or inconsistent votes: {count, distinct, same_votes}")
        ranked = db.execute(f"""
            SELECT variant, ({VOTE_SQL}) AS votes, predicted_log10_kd_um
            FROM library_predictions
            WHERE ({VOTE_SQL}) >= 4
            ORDER BY predicted_log10_kd_um ASC, variant COLLATE BINARY ASC
        """).fetchall()
        expected = db.execute("""
            SELECT rank, variant FROM reference_ranking ORDER BY rank
        """).fetchall()
    if any(not math.isfinite(r[2]) for r in ranked):
        raise ValueError("Missing or invalid log affinity")
    observed = [(i, row[0]) for i, row in enumerate(ranked, 1)]
    if len(observed) != manifest["at_least_4_votes"] or observed != expected:
        raise ValueError("The reconstructed ranking does not match the complete reference.")
    if sum(v == 5 for _, v, _ in ranked) != manifest["5_votes"]:
        raise ValueError("Unexpected number of unanimous candidates.")
    top = ranked[:math.ceil(.10 * len(ranked))]
    if len(top) != manifest["top_tenth_count"] or sum(v == 5 for _, v, _ in top) != manifest["5_votes_in_top_tenth"]:
        raise ValueError("The top-10% summary does not match the reference.")
    return [{
        "rank": i, "variant": variant, "selectivity_votes": votes,
        "predicted_log10_kd_um": log, "predicted_kd_um": 10 ** log,
    } for i, (variant, votes, log) in enumerate(ranked, 1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DEFAULT_DB)
    parser.add_argument("--top", type=int, default=3, help="number of rows to display")
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be positive")
    rows = reproduce(args.database)
    print(json.dumps(rows[:args.top], indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
