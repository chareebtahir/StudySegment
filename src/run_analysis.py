"""Run every lecture experiment and write figures plus metrics.json."""

from __future__ import annotations

import json
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage
from sklearn.metrics import adjusted_rand_score, silhouette_score

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from src.pipeline import (  # noqa: E402
    FEATURES,
    FEATURE_LABELS,
    competitive,
    distance_map,
    fit_gmm,
    k_search,
    linkage_compare,
    load_features,
    make_students,
    moons,
    name_clusters,
    numpy_kmeans,
    pca_report,
    profiles,
    scale,
    sklearn_kmeans,
    som_winners,
    train_som,
)

FIG = os.path.join(ROOT, "docs", "figures")
DATA = os.path.join(ROOT, "data")
os.makedirs(FIG, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
})

INK = "#1E222B"
TEAL = "#0E6B6B"
NAVY = "#0B3A5B"
COLORS = ["#0E6B6B", "#C47B2B", "#1A5DAB", "#A33A3A", "#5C4B8A", "#3D6B4F"]


def save(fig, name):
    path = os.path.join(FIG, name)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(path)
    return path


def scatter_pca(Z, labels, title, name, centers_z=None):
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for c in sorted(set(labels)):
        m = labels == c
        ax.scatter(Z[m, 0], Z[m, 1], s=18, alpha=0.85, c=COLORS[int(c) % len(COLORS)],
                   label=f"Cluster {c}", edgecolors="none")
    if centers_z is not None:
        ax.scatter(centers_z[:, 0], centers_z[:, 1], marker="X", s=120, c="black",
                   label="Centre", zorder=5)
    ax.set_xlabel("Principal component 1")
    ax.set_ylabel("Principal component 2")
    ax.set_title(title, color=NAVY, fontweight="bold")
    ax.legend(frameon=False, fontsize=8, loc="best")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    return save(fig, name)


def main():
    df = make_students()
    csv_path = os.path.join(DATA, "students.csv")
    df.to_csv(csv_path, index=False)
    X_raw, planted = load_features(df)
    X, scaler = scale(X_raw)
    planted_codes = pd.Series(planted).astype("category").cat.codes.to_numpy()

    pca = pca_report(X)
    Z = pca["Z"]
    from sklearn.decomposition import PCA
    pca2 = PCA(n_components=2, random_state=42).fit(X)

    inertias, silhouettes, best_k = k_search(X, 1, 8)
    labels4, centers4, inertia4 = sklearn_kmeans(X, 4)
    labels2, _, inertia2 = sklearn_kmeans(X, 2)
    labels5, _, inertia5 = sklearn_kmeans(X, 5)

    scatter_pca(Z, labels4, "K-means, K = 4, drawn on the first two principal components",
                "fig_kmeans_k4.png", centers_z=pca2.transform(centers4))
    scatter_pca(Z, labels2, "K-means, K = 2, on the same two components", "fig_kmeans_k2.png")
    scatter_pca(Z, labels5, "K-means, K = 5, on the same two components", "fig_kmeans_k5.png")

    np_labels, np_centers = numpy_kmeans(X, k=4, iters=8, seed=1)
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    ax.scatter(Z[:, 0], Z[:, 1], s=12, c="#D9E2E8", edgecolors="none")
    sk_z = pca2.transform(centers4)
    np_z = pca2.transform(np_centers)
    ax.scatter(sk_z[:, 0], sk_z[:, 1], marker="X", s=140, c=TEAL, label="scikit-learn centres", zorder=5)
    ax.scatter(np_z[:, 0], np_z[:, 1], marker="o", s=80, facecolors="none",
               edgecolors="#C47B2B", linewidths=2, label="NumPy centres (15 updates)", zorder=5)
    ax.set_title("Where the two K-means runs placed their centres", color=NAVY, fontweight="bold")
    ax.set_xlabel("Principal component 1")
    ax.set_ylabel("Principal component 2")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    save(fig, "fig_numpy_vs_sklearn.png")

    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.2))
    ks = list(range(1, 9))
    axes[0].plot(ks, [inertias[k] for k in ks], marker="o", color=TEAL)
    axes[0].set_title("Elbow (inertia)", color=NAVY, fontweight="bold")
    axes[0].set_xlabel("K")
    axes[0].set_ylabel("Inertia")
    axes[0].set_xticks(ks)
    axes[0].grid(True, alpha=0.25)
    sk = list(range(2, 9))
    axes[1].plot(sk, [silhouettes[k] for k in sk], marker="o", color=NAVY)
    axes[1].set_title("Mean silhouette", color=NAVY, fontweight="bold")
    axes[1].set_xlabel("K")
    axes[1].set_ylabel("Silhouette")
    axes[1].set_xticks(sk)
    axes[1].grid(True, alpha=0.25)
    fig.tight_layout()
    save(fig, "fig_choose_k.png")

    # overlapping copy
    df_hard = make_students(spread=2.4, seed=42, bleed=0.0)
    Xh, _ = scale(load_features(df_hard)[0])
    _, sil_hard, best_hard = k_search(Xh, 1, 8)
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(sk, [silhouettes[k] for k in sk], marker="o", color=TEAL, label="Original spread")
    ax.plot(sk, [sil_hard[k] for k in sk], marker="o", color="#A33A3A", label="Wider spread (×2.4)")
    ax.set_title("Silhouette when the groups overlap more", color=NAVY, fontweight="bold")
    ax.set_xlabel("K")
    ax.set_ylabel("Mean silhouette")
    ax.set_xticks(sk)
    ax.legend(frameon=False, fontsize=8)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    save(fig, "fig_overlap_silhouette.png")

    # hierarchical on 40 rows
    rng = np.random.default_rng(42)
    sample_idx = rng.choice(len(X), size=40, replace=False)
    Xs = X[sample_idx]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6))
    cuts = {}
    for ax, method in zip(axes, ("ward", "single")):
        Zlink = linkage(Xs, method=method)
        dendrogram(Zlink, ax=ax, no_labels=True, color_threshold=0, above_threshold_color=TEAL)
        labels_h = fcluster(Zlink, t=4, criterion="maxclust")
        counts = {int(c): int((labels_h == c).sum()) for c in sorted(set(labels_h))}
        cuts[method] = counts
        ax.set_title(f"{method.capitalize()} linkage, 40 students", color=NAVY, fontweight="bold")
        ax.set_ylabel("Distance")
        ax.set_xlabel("Students (labels hidden)")
    fig.tight_layout()
    save(fig, "fig_dendrogram.png")

    link = linkage_compare(X, k=4)
    link_rows = []
    for method, info in link.items():
        ari = float(adjusted_rand_score(planted_codes, info["labels"]))
        link_rows.append({
            "method": method,
            "silhouette": round(info["silhouette"], 3),
            "ari_vs_planted": round(ari, 3),
        })

    Xm, ym, moon_rows = moons()
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 6.2))
    order = ["ward", "complete", "average", "single", "kmeans"]
    for ax, method in zip(axes.ravel(), order):
        lab = moon_rows[method]["labels"]
        for c in (0, 1):
            m = lab == c
            ax.scatter(Xm[m, 0], Xm[m, 1], s=12, c=COLORS[c], edgecolors="none")
        ax.set_title(f"{method}  ARI {moon_rows[method]['ari']:.2f}", fontsize=10, color=NAVY)
        ax.set_xticks([])
        ax.set_yticks([])
    axes.ravel()[-1].axis("off")
    fig.suptitle("Two-moons data: linkage compared with K-means", color=NAVY, fontweight="bold")
    fig.tight_layout()
    save(fig, "fig_moons.png")

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    comps = np.arange(1, len(pca["ratios"]) + 1)
    ax.bar(comps, [r * 100 for r in pca["ratios"]], color=TEAL, label="This component")
    ax.plot(comps, [c * 100 for c in pca["cumulative"]], marker="o", color=NAVY, label="Cumulative")
    ax.axhline(95, color="#A33A3A", ls="--", lw=1, label="95%")
    ax.set_xlabel("Component")
    ax.set_ylabel("Explained variance (%)")
    ax.set_title("PCA on the six scaled study features", color=NAVY, fontweight="bold")
    ax.set_xticks(comps)
    ax.legend(frameon=False, fontsize=8)
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    save(fig, "fig_pca.png")

    weights = train_som(X, grid=6, iters=2500, seed=42)
    winners = som_winners(weights, X, n=8, seed=7)
    umat = distance_map(weights)
    # colour cells by majority planted group of students who land there
    winner_all = []
    for i in range(len(X)):
        dist = np.linalg.norm(weights - X[i], axis=2)
        bi, bj = np.unravel_index(int(np.argmin(dist)), dist.shape)
        winner_all.append((bi, bj))
    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    im = ax.imshow(umat, cmap="YlGnBu", origin="upper")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Mean distance to neighbours")
    ax.set_title("SOM distance map (6 × 6)", color=NAVY, fontweight="bold")
    ax.set_xlabel("Column")
    ax.set_ylabel("Row")
    fig.tight_layout()
    save(fig, "fig_som.png")

    proto, comp_labels = competitive(X, k=4, passes=20, lr=0.05, seed=42)
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    ax.scatter(Z[:, 0], Z[:, 1], s=12, c="#D9E2E8", edgecolors="none")
    ax.scatter(pca2.transform(centers4)[:, 0], pca2.transform(centers4)[:, 1],
               marker="X", s=140, c=TEAL, label="K-means centres", zorder=5)
    ax.scatter(pca2.transform(proto)[:, 0], pca2.transform(proto)[:, 1],
               marker="D", s=70, c="#C47B2B", label="Competitive prototypes", zorder=5)
    ax.set_title("Competitive-learning prototypes after 20 passes", color=NAVY, fontweight="bold")
    ax.set_xlabel("Principal component 1")
    ax.set_ylabel("Principal component 2")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    save(fig, "fig_competitive.png")

    gmm = fit_gmm(X, k=4, seed=42)
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    conf = gmm["proba"].max(axis=1)
    sc = ax.scatter(Z[:, 0], Z[:, 1], c=conf, s=16, cmap="viridis", edgecolors="none")
    fig.colorbar(sc, ax=ax, fraction=0.046, pad=0.04, label="Highest component probability")
    for key, marker in (("sure_index", "o"), ("shared_index", "s")):
        i = gmm[key]
        ax.scatter(Z[i, 0], Z[i, 1], marker=marker, s=90, facecolors="none",
                   edgecolors="black", linewidths=1.4, zorder=5)
    ax.set_title("Gaussian mixture: certain point (circle) and split point (square)",
                 color=NAVY, fontweight="bold")
    ax.set_xlabel("Principal component 1")
    ax.set_ylabel("Principal component 2")
    fig.tight_layout()
    save(fig, "fig_gmm.png")

    prof = profiles(df, labels4)
    names = name_clusters(prof)
    for row in prof:
        row["name"] = names[row["cluster"]]

    # centre distance between numpy and sklearn after greedy matching
    from scipy.optimize import linear_sum_assignment
    cost = np.linalg.norm(np_centers[:, None, :] - centers4[None, :, :], axis=2)
    r, c = linear_sum_assignment(cost)
    matched = [float(cost[i, j]) for i, j in zip(r, c)]

    scale_means = X.mean(axis=0).round(4).tolist()
    scale_stds = X.std(axis=0).round(4).tolist()

    metrics = {
        "n_students": int(len(df)),
        "features": FEATURES,
        "feature_labels": FEATURE_LABELS,
        "planted_counts": df["planted_group"].value_counts().to_dict(),
        "scaled_means": scale_means,
        "scaled_stds": scale_stds,
        "inertias": {str(k): round(v, 2) for k, v in inertias.items()},
        "silhouettes": {str(k): (None if v is None else round(v, 3)) for k, v in silhouettes.items()},
        "best_k_silhouette": int(best_k),
        "inertia_k2": round(inertia2, 2),
        "inertia_k4": round(inertia4, 2),
        "inertia_k5": round(inertia5, 2),
        "ari_kmeans_k4": round(float(adjusted_rand_score(planted_codes, labels4)), 3),
        "ari_numpy_vs_sklearn": round(float(adjusted_rand_score(labels4, np_labels)), 3),
        "numpy_center_distances": [round(d, 3) for d in matched],
        "hard_silhouettes": {str(k): round(v, 3) for k, v in sil_hard.items() if v is not None},
        "best_k_hard": int(best_hard),
        "dendrogram_counts": cuts,
        "linkages": link_rows,
        "moons": {m: round(moon_rows[m]["ari"], 3) for m in moon_rows},
        "pca_ratios": [round(r, 4) for r in pca["ratios"]],
        "pca_cumulative": [round(c, 4) for c in pca["cumulative"]],
        "pca_n95": int(pca["n95"]),
        "pca_mse_2": round(pca["mse_2"], 4),
        "som_winners": [
            {
                "student_id": df.iloc[w["index"]]["student_id"],
                "row": w["row"],
                "col": w["col"],
                "planted": df.iloc[w["index"]]["planted_group"],
                "study_hours": round(float(df.iloc[w["index"]]["study_hours"]), 2),
                "attendance": round(float(df.iloc[w["index"]]["attendance"]), 1),
            }
            for w in winners
        ],
        "competitive_ari_vs_kmeans": round(float(adjusted_rand_score(labels4, comp_labels)), 3),
        "gmm_ari": round(float(adjusted_rand_score(planted_codes, gmm["labels"])), 3),
        "gmm_sure": {
            "student_id": df.iloc[gmm["sure_index"]]["student_id"],
            "proba": [round(p, 3) for p in gmm["sure_proba"]],
        },
        "gmm_shared": {
            "student_id": df.iloc[gmm["shared_index"]]["student_id"],
            "proba": [round(p, 3) for p in gmm["shared_proba"]],
        },
        "gmm_weights": [round(w, 3) for w in gmm["weights"]],
        "profiles": prof,
        "silhouette_k4": round(float(silhouette_score(X, labels4)), 3),
    }
    out = os.path.join(ROOT, "docs", "metrics.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("Wrote", out)
    print("best K", best_k, "hard", best_hard, "ARI k4", metrics["ari_kmeans_k4"])
    print("moons", metrics["moons"])
    print("pca", metrics["pca_ratios"], "n95", metrics["pca_n95"], "mse", metrics["pca_mse_2"])
    print("profiles", prof)


if __name__ == "__main__":
    main()
