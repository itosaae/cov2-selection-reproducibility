"""Optional check: refit the published analysis's affinity model using authorized training labels."""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.svm import SVR

from reproduce_selection import DEFAULT_DB, connect

ALPHABET = "ACDEFGHIKLMNPQRSTVWY"


def encode(sequences):
    index = {a: i for i, a in enumerate(ALPHABET)}
    if any(len(s) != 5 or set(s) - index.keys() for s in sequences):
        raise ValueError("Expected ordered five-residue CDR-L1 segments.")
    return np.eye(20)[[[index[a] for a in s] for s in sequences]].reshape(len(sequences), 100)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("training", type=Path, help="JSON array with variant and actual_kd_um fields")
    parser.add_argument("--database", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    cohort = json.loads(args.training.read_text(encoding="utf-8"))
    sequences = [r["variant"] for r in cohort]
    kd = np.asarray([r["actual_kd_um"] for r in cohort], dtype=float)
    if len(sequences) != 228 or len(set(sequences)) != 228 or not np.isfinite(kd).all() or np.any(kd <= 0):
        raise ValueError("Expected 228 unique variants and positive finite measured KD values.")
    reg = SVR(kernel="rbf", C=10.0, epsilon=.1, gamma=.01)
    reg.fit(encode(sequences), np.log10(kd))
    with connect(args.database) as db:
        held = db.execute("SELECT variant, predicted_log10_kd_um FROM library_predictions ORDER BY variant").fetchall()
    variants, log_snapshot = zip(*held)
    calculated = reg.predict(encode(variants))
    delta = float(np.max(np.abs(calculated - log_snapshot)))
    print(json.dumps({"variants_checked": len(held), "max_absolute_delta_log10_kd": delta}))
    if not np.allclose(calculated, log_snapshot, rtol=0, atol=1e-9):
        raise SystemExit("Predictions differ from the frozen affinity snapshot.")


if __name__ == "__main__":
    main()
