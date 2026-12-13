"""Unsupervised study-pattern pipeline used by the AIC354 project report.

The public fit methods never read planted_group. That column exists only so
the generator check can measure agreement after clustering.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

FEATURES = [
    "study_hours",
    "attendance",
    "assignment_score",
    "quiz_average",
    "library_visits",
    "sleep_hours",
]

FEATURE_LABELS = {
    "study_hours": "Study hours / day",
    "attendance": "Attendance %",
    "assignment_score": "Assignment score",
    "quiz_average": "Quiz average",
    "library_visits": "Library visits / week",
    "sleep_hours": "Sleep hours",
}


def make_students(n_per: int = 120, spread: float = 1.0, seed: int = 42, bleed: float = 0.10) -> pd.DataFrame:
    """Synthetic campus-style rows. Not real CU student records.

    bleed is the fraction of rows pulled toward another group's mean so a
    few students sit between patterns. The hard-overlap experiment passes
    bleed=0 and raises spread instead.
    """
    rng = np.random.default_rng(seed)
    specs = [
        ("Steady", [(7.0, 0.55), (92, 3.5), (85, 5), (82, 5), (4.5, 0.7), (7.6, 0.35)]),
        ("Crammer", [(6.4, 0.7), (58, 5), (66, 6), (61, 6), (1.4, 0.5), (5.1, 0.45)]),
        ("At risk", [(1.5, 0.45), (50, 7), (40, 7), (36, 7), (0.7, 0.4), (6.5, 0.8)]),
        ("Regular", [(4.0, 0.45), (83, 4), (70, 5), (66, 5), (2.8, 0.55), (7.2, 0.35)]),
    ]
    clips = [(0.2, 12), (30, 100), (0, 100), (0, 100), (0, 10), (3.5, 10)]
    rows = []
    for name, stats in specs:
        for i in range(n_per):
            vals = []
            for (mean, std), (lo, hi) in zip(stats, clips):
                v = float(rng.normal(mean, std * spread))
                vals.append(float(np.clip(v, lo, hi)))
            rows.append(vals + [name])
    df = pd.DataFrame(rows, columns=FEATURES + ["planted_group"])
    if bleed > 0:
        means = df.groupby("planted_group")[FEATURES].mean()
        groups = list(means.index)
        for i in df.index:
            if rng.random() >= bleed:
                continue
            others = [g for g in groups if g != df.at[i, "planted_group"]]
            donor = others[int(rng.integers(0, len(others)))]
            for f in FEATURES:
                df.at[i, f] = round(0.40 * float(df.at[i, f]) + 0.60 * float(means.loc[donor, f]), 4)
    df.insert(0, "student_id", [f"S{i:03d}" for i in range(1, len(df) + 1)])
    return df.sample(frac=1.0, random_state=seed).reset_index(drop=True)


def load_features(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray | None]:
    X = df[FEATURES].to_numpy(dtype=float)
    planted = df["planted_group"].to_numpy() if "planted_group" in df.columns else None
    return X, planted


def scale(X: np.ndarray) -> tuple[np.ndarray, StandardScaler]:
    scaler = StandardScaler()
    return scaler.fit_transform(X), scaler


def numpy_kmeans(X: np.ndarray, k: int = 4, iters: int = 15, seed: int = 42):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=k, replace=False)
    centers = X[idx].astype(float).copy()
    labels = np.zeros(len(X), dtype=int)
    for _ in range(iters):
        dist = np.linalg.norm(X[:, None, :] - centers[None, :, :], axis=2)
        labels = np.argmin(dist, axis=1)
        for j in range(k):
            members = X[labels == j]
            if len(members):
                centers[j] = members.mean(axis=0)
    return labels, centers


def sklearn_kmeans(X: np.ndarray, k: int, seed: int = 42) -> tuple[np.ndarray, np.ndarray, float]:
    model = KMeans(n_clusters=k, n_init=10, random_state=seed)
    labels = model.fit_predict(X)
    return labels, model.cluster_centers_, float(model.inertia_)


def k_search(X: np.ndarray, k_min: int = 1, k_max: int = 8, seed: int = 42):
    inertias = {}
    silhouettes = {}
    for k in range(k_min, k_max + 1):
        labels, _, inertia = sklearn_kmeans(X, k, seed=seed)
        inertias[k] = inertia
        if k >= 2 and len(set(labels)) > 1:
            silhouettes[k] = float(silhouette_score(X, labels))
        else:
            silhouettes[k] = None
    valid = {k: v for k, v in silhouettes.items() if v is not None}
    best = max(valid, key=valid.get) if valid else None
    return inertias, silhouettes, best


def linkage_compare(X: np.ndarray, k: int = 4):
    out = {}
    for method in ("ward", "complete", "average", "single"):
        labels = AgglomerativeClustering(n_clusters=k, linkage=method).fit_predict(X)
        out[method] = {
            "labels": labels,
            "silhouette": float(silhouette_score(X, labels)) if len(set(labels)) > 1 else None,
        }
    return out


def moons(n: int = 200, noise: float = 0.05, seed: int = 42):
    from sklearn.datasets import make_moons

    X, y = make_moons(n_samples=n, noise=noise, random_state=seed)
    rows = {}
    for method in ("ward", "complete", "average", "single"):
        labels = AgglomerativeClustering(n_clusters=2, linkage=method).fit_predict(X)
        rows[method] = {
            "labels": labels,
            "ari": float(adjusted_rand_score(y, labels)),
        }
    km = KMeans(n_clusters=2, n_init=10, random_state=seed).fit_predict(X)
    rows["kmeans"] = {"labels": km, "ari": float(adjusted_rand_score(y, km))}
    return X, y, rows


def pca_report(X: np.ndarray):
    pca = PCA(random_state=42).fit(X)
    ratios = pca.explained_variance_ratio_
    cumulative = np.cumsum(ratios)
    n95 = int(np.searchsorted(cumulative, 0.95) + 1)
    reduced = PCA(n_components=2, random_state=42).fit(X)
    recon = reduced.inverse_transform(reduced.transform(X))
    mse = float(np.mean((X - recon) ** 2))
    return {
        "ratios": ratios.tolist(),
        "cumulative": cumulative.tolist(),
        "n95": n95,
        "mse_2": mse,
        "Z": reduced.transform(X),
    }


def train_som(X: np.ndarray, grid: int = 6, iters: int = 2500, seed: int = 42):
    rng = np.random.default_rng(seed)
    picks = rng.choice(len(X), size=grid * grid, replace=False)
    weights = X[picks].astype(float).reshape(grid, grid, X.shape[1]).copy()
    coords = np.indices((grid, grid)).transpose(1, 2, 0).astype(float)
    lr0, sigma0 = 0.5, 2.0
    for t in range(iters):
        x = X[int(rng.integers(0, len(X)))]
        dist = np.linalg.norm(weights - x, axis=2)
        bi, bj = np.unravel_index(int(np.argmin(dist)), dist.shape)
        frac = 1.0 - (t / iters)
        lr = lr0 * frac
        sigma = max(sigma0 * frac, 0.4)
        d2 = (coords[:, :, 0] - bi) ** 2 + (coords[:, :, 1] - bj) ** 2
        neigh = np.exp(-d2 / (2 * sigma ** 2))
        weights += lr * neigh[:, :, None] * (x - weights)
    return weights


def som_winners(weights: np.ndarray, X: np.ndarray, n: int = 8, seed: int = 7):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=n, replace=False)
    rows = []
    for i in idx:
        dist = np.linalg.norm(weights - X[i], axis=2)
        bi, bj = np.unravel_index(int(np.argmin(dist)), dist.shape)
        rows.append({"index": int(i), "row": int(bi), "col": int(bj)})
    return rows


def distance_map(weights: np.ndarray) -> np.ndarray:
    g = weights.shape[0]
    umat = np.zeros((g, g))
    for i in range(g):
        for j in range(g):
            nbrs = []
            if i > 0:
                nbrs.append(weights[i - 1, j])
            if i + 1 < g:
                nbrs.append(weights[i + 1, j])
            if j > 0:
                nbrs.append(weights[i, j - 1])
            if j + 1 < g:
                nbrs.append(weights[i, j + 1])
            umat[i, j] = np.mean([np.linalg.norm(weights[i, j] - n) for n in nbrs])
    return umat


def competitive(X: np.ndarray, k: int = 4, passes: int = 20, lr: float = 0.05, seed: int = 42):
    rng = np.random.default_rng(seed)
    proto = X[rng.choice(len(X), size=k, replace=False)].astype(float).copy()
    for _ in range(passes):
        order = rng.permutation(len(X))
        for i in order:
            x = X[i]
            j = int(np.argmin(np.linalg.norm(proto - x, axis=1)))
            proto[j] += lr * (x - proto[j])
    labels = np.argmin(np.linalg.norm(X[:, None, :] - proto[None, :, :], axis=2), axis=1)
    return proto, labels


def fit_gmm(X: np.ndarray, k: int = 4, seed: int = 42):
    model = GaussianMixture(n_components=k, random_state=seed, n_init=3)
    labels = model.fit_predict(X)
    proba = model.predict_proba(X)
    confidence = proba.max(axis=1)
    # split = 1 - max probability, higher means the point is shared
    split = 1.0 - confidence
    sure = int(np.argmax(confidence))
    shared = int(np.argmax(split))
    return {
        "labels": labels,
        "proba": proba,
        "sure_index": sure,
        "shared_index": shared,
        "sure_proba": proba[sure].tolist(),
        "shared_proba": proba[shared].tolist(),
        "weights": model.weights_.tolist(),
    }


def profiles(df: pd.DataFrame, labels: np.ndarray) -> list[dict]:
    work = df[FEATURES].copy()
    work["cluster"] = labels
    rows = []
    for c, part in work.groupby("cluster"):
        means = {f: round(float(part[f].mean()), 2) for f in FEATURES}
        means["cluster"] = int(c)
        means["count"] = int(len(part))
        rows.append(means)
    return rows


def name_clusters(profile_rows: list[dict]) -> dict[int, str]:
    """Plain names from the means. Highest quiz+assignment is the strong group."""
    remaining = {r["cluster"]: r for r in profile_rows}
    names = {}
    strong = max(remaining, key=lambda c: remaining[c]["quiz_average"] + remaining[c]["assignment_score"])
    names[strong] = "Steady high performers"
    del remaining[strong]
    weak = min(remaining, key=lambda c: remaining[c]["quiz_average"] + remaining[c]["attendance"])
    names[weak] = "At-risk pattern"
    del remaining[weak]
    cram = min(remaining, key=lambda c: remaining[c]["attendance"])
    names[cram] = "Low-attendance workers"
    del remaining[cram]
    for c in remaining:
        names[c] = "Steady mid-range"
    return names
