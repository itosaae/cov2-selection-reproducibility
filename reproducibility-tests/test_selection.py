import hashlib
import json
import math
import unittest

from reproduce_selection import DEFAULT_DB, HERE, connect, reproduce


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
        self.assertEqual(len(self.rows), 2106)
        self.assertEqual(sum(r["selectivity_votes"] == 5 for r in self.rows), 967)
        self.assertEqual(sum(r["selectivity_votes"] == 5 for r in self.rows[:211]), 77)

    def test_affinity_training_snapshot(self):
        manifest = json.loads(DEFAULT_DB.with_name("manifest.json").read_text(encoding="utf-8"))
        source = manifest["affinity_training"]
        training = (HERE / "training-datasets" / source["filename"]).read_bytes()
        self.assertEqual(hashlib.sha256(training).hexdigest(), source["sha256"])
        rows = json.loads(training)
        self.assertEqual(len(rows), source["records"])
        self.assertEqual(len({r["variant"] for r in rows}), 228)
        self.assertTrue(all(set(r) == {"variant", "actual_kd_um"} and math.isfinite(r["actual_kd_um"])
                            and r["actual_kd_um"] > 0 for r in rows))

    def test_reported_candidates(self):
        expected = [
            ("EYRAF", 4, 1.6685566685428623),
            ("DLAIV", 4, 1.6692387989088373),
            ("SLAIF", 5, 1.7075830547606785),
        ]
        for rank, ((seq, votes, kd), actual) in enumerate(zip(expected, self.rows), 1):
            self.assertEqual((actual["rank"], actual["variant"], actual["selectivity_votes"]),
                             (rank, seq, votes))
            self.assertTrue(math.isclose(actual["predicted_kd_um"], kd, abs_tol=1e-12, rel_tol=0))


if __name__ == "__main__":
    unittest.main()
