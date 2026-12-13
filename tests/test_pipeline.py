"""Checks that were actually run for Chapter 10. One case is expected to fail."""

from __future__ import annotations

import os
import sys
import traceback
import unittest

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from src.pipeline import (  # noqa: E402
    FEATURES,
    competitive,
    fit_gmm,
    make_students,
    numpy_kmeans,
    scale,
    sklearn_kmeans,
    train_som,
)


def silhouette_unprotected(X, k):
    """The first version called silhouette even for K = 1. sklearn refuses that."""
    from sklearn.metrics import silhouette_score

    labels, _, _ = sklearn_kmeans(X, k)
    return float(silhouette_score(X, labels))


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = make_students(n_per=40, seed=42)
        cls.X, _ = scale(cls.df[FEATURES].to_numpy(float))

    def test_row_count(self):
        self.assertEqual(len(self.df), 160)
        self.assertEqual(list(self.df.columns[:7]), ["student_id"] + FEATURES)

    def test_scaled_moments(self):
        self.assertTrue(np.allclose(self.X.mean(axis=0), 0, atol=1e-8))
        self.assertTrue(np.allclose(self.X.std(axis=0), 1, atol=1e-6))

    def test_kmeans_label_length(self):
        labels, centers, inertia = sklearn_kmeans(self.X, 4)
        self.assertEqual(len(labels), len(self.X))
        self.assertEqual(centers.shape, (4, 6))
        self.assertGreater(inertia, 0)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            pd.read_csv(os.path.join(ROOT, "data", "does-not-exist.csv"))

    def test_silhouette_k1_fails(self):
        silhouette_unprotected(self.X, 1)

    def test_gmm_rows_sum_to_one(self):
        gmm = fit_gmm(self.X, k=4)
        sums = gmm["proba"].sum(axis=1)
        self.assertTrue(np.allclose(sums, 1.0, atol=1e-6))

    def test_som_winner_inside_grid(self):
        weights = train_som(self.X, grid=4, iters=200, seed=1)
        x = self.X[0]
        dist = np.linalg.norm(weights - x, axis=2)
        bi, bj = np.unravel_index(int(np.argmin(dist)), dist.shape)
        self.assertTrue(0 <= bi < 4 and 0 <= bj < 4)

    def test_competitive_finite(self):
        proto, labels = competitive(self.X, k=4, passes=5, lr=0.05, seed=1)
        self.assertTrue(np.isfinite(proto).all())
        self.assertEqual(len(labels), len(self.X))

    def test_numpy_kmeans_runs(self):
        labels, centers = numpy_kmeans(self.X, k=4, iters=15, seed=1)
        self.assertEqual(len(set(labels)), 4)
        self.assertTrue(np.isfinite(centers).all())


def run_and_record():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PipelineTests)
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    failed = {}
    for test, tb in result.failures + result.errors:
        failed[test.id().split(".")[-1]] = tb.strip().splitlines()[-1]
    rows = []
    for test in suite:
        name = test.id().split(".")[-1]
        if name in failed:
            rows.append((name, "FAIL", failed[name]))
        else:
            rows.append((name, "PASS", ""))
    return rows


if __name__ == "__main__":
    for name, status, detail in run_and_record():
        print(f"{status:4}  {name}  {detail}")
