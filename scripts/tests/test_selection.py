import csv
import hashlib
import json
import math
import unittest

from scripts.reproduce_selection import DEFAULT_DB, HERE, connect, reproduce


class TestSelection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = reproduce()

    def test_database_integrity(self):
        with connect(DEFAULT_DB) as db:
            self.assertEqual(db.execute("PRAGMA quick_check").fetchone(), ("ok",))
        manifest = json.loads(DEFAULT_DB.with_name("manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(hashlib.sha256(DEFAULT_DB.read_bytes()).hexdigest(), manifest["database_sha256"])

    def test_library_and_selected_counts(self):
        self.assertEqual(len(self.rows), 1799)
        self.assertEqual(sum(r["selectivity_votes"] == 5 for r in self.rows), 904)
        self.assertEqual(sum(r["selectivity_votes"] == 5 for r in self.rows[:180]), 53)

    def test_affinity_training_snapshot(self):
        manifest = json.loads(DEFAULT_DB.with_name("manifest.json").read_text(encoding="utf-8"))
        source = manifest["affinity_training"]
        training = (HERE / "02-qc-datasets" / source["filename"]).read_bytes()
        self.assertEqual(hashlib.sha256(training).hexdigest(), source["sha256"])
        rows = json.loads(training)
        self.assertEqual(len(rows), source["records"])
        self.assertEqual(len({r["variant"] for r in rows}), 228)
        self.assertTrue(
            all(
                set(r) == {"variant", "actual_kd_um"}
                and math.isfinite(r["actual_kd_um"])
                and r["actual_kd_um"] > 0
                for r in rows
            )
        )

    def test_export_matches_all_database_rows(self):
        with DEFAULT_DB.with_name("ranked_candidates.csv").open() as f:
            saved = list(csv.DictReader(f))
        self.assertEqual(len(saved), len(self.rows))
        for r, ref in zip(saved, self.rows):
            for k, value in ref.items():
                self.assertEqual(type(value)(r[k]), value)
        readme = DEFAULT_DB.with_name("README.md").read_text()
        for r in self.rows[:10]:
            self.assertIn(
                "| {rank} | {variant} | {selectivity_votes}/5 | {predicted_kd_um:.5f} |".format(**r), readme
            )

    def test_top_candidates(self):
        expected = [
            ("DLAIV", 5, 1.7353752829119395),
            ("SLAIF", 4, 1.7841714833126525),
            ("ELAIV", 4, 1.824412059178966),
        ]
        for rank, ((seq, votes, kd), actual) in enumerate(zip(expected, self.rows), 1):
            self.assertEqual(
                (actual["rank"], actual["variant"], actual["selectivity_votes"]), (rank, seq, votes)
            )
            self.assertTrue(math.isclose(actual["predicted_kd_um"], kd, abs_tol=1e-12, rel_tol=0))


if __name__ == "__main__":
    unittest.main()
