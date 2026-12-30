"""Checks for the training-only transformations used by the affinity search."""

import unittest
from unittest.mock import patch
import numpy as np
from sklearn.model_selection import KFold, ParameterGrid
from sklearn.preprocessing import StandardScaler
from scripts.affinity import GRIDS, SEED, choose, estimator


class TestRegression(unittest.TestCase):
    def test_scaling_for_every_regressor(self):
        self.assertEqual(len(ParameterGrid(GRIDS["rbf_svr"])), 42)
        for name in GRIDS:
            obj = estimator(name, SEED).steps[0][1]
            self.assertIsInstance(obj, StandardScaler)
            self.assertTrue(obj.with_mean and obj.with_std)

    def test_only_training_samples_are_used(self):
        x = np.arange(96, dtype=float).reshape(24, 4)
        y = np.linspace(-1, 1, len(x))
        split = KFold(4, shuffle=True, random_state=SEED + 1)
        seen = []
        original = StandardScaler.fit

        def record(self, values, *args, **kwargs):
            seen.append(tuple(values[:, 0]))
            return original(self, values, *args, **kwargs)

        with patch.object(StandardScaler, "fit", record):
            choose("ridge", SEED + 1, split, x[:20], y[:20])
        expected = [tuple(x[i, 0]) for i, _ in split.split(x[:20])]
        self.assertEqual(seen, expected * len(ParameterGrid(GRIDS["ridge"])) + [tuple(x[:20, 0])])
