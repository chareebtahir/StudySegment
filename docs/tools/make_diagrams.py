"""Architecture and UML figures for the StudySegment report."""

from __future__ import annotations

import os

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "docs", "diagrams")
os.makedirs(OUT, exist_ok=True)

INK = "#1E222B"
NAVY = "#0B3A5B"
TEAL = "#0E6B6B"
LIGHT = "#E7F2F2"
EDGE = "#3A3F4B"
GOLD = "#C47B2B"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(path)


def box(ax, x, y, w, h, text, fc=LIGHT, ec=NAVY, size=8.5):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=fc, edgecolor=ec, linewidth=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=size, color=INK, fontfamily="DejaVu Sans", linespacing=1.25)


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
        color=EDGE, lw=1.1))


def class_box(ax, x, y, w, title, attrs, methods):
    line = 0.24
    title_h = 0.38
    attr_h = 0.16 + line * len(attrs)
    meth_h = 0.14 + line * len(methods)
    h = title_h + attr_h + meth_h
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=EDGE, lw=1.15, zorder=2))
    ax.add_patch(Rectangle((x, y + h - title_h), w, title_h, facecolor=LIGHT, edgecolor=EDGE, lw=1.15, zorder=3))
    ax.text(x + w / 2, y + h - title_h / 2, title, ha="center", va="center",
            fontsize=8, fontweight="bold", color=NAVY, fontfamily="DejaVu Sans", zorder=4)
    split = y + meth_h
    ax.plot([x, x + w], [split, split], color=EDGE, lw=0.7, zorder=4)
    ax.text(x + 0.1, y + h - title_h - 0.08, "\n".join(attrs), ha="left", va="top",
            fontsize=7, color=INK, fontfamily="DejaVu Sans", linespacing=1.35, zorder=4)
    ax.text(x + 0.1, split - 0.08, "\n".join(methods), ha="left", va="top",
            fontsize=7, color=INK, fontfamily="DejaVu Sans", linespacing=1.35, zorder=4)
    return h


def architecture():
    fig, ax = plt.subplots(figsize=(11.2, 6.4))
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("StudySegment pipeline", fontsize=13, fontweight="bold", color=NAVY, pad=8)
    box(ax, 0.3, 2.5, 2.0, 1.3, "students.csv\n6 study features\n480 synthetic rows")
    box(ax, 3.0, 2.5, 2.0, 1.3, "StandardScaler\nmean 0, spread 1\nplanted label kept out")
    box(ax, 5.7, 4.35, 2.2, 1.15, "Choose K\ninertia + silhouette")
    box(ax, 5.7, 2.55, 2.2, 1.35, "Models\nK-means, hierarchical,\nPCA, SOM, GMM")
    box(ax, 5.7, 0.7, 2.2, 1.25, "NumPy checks\n15-step K-means,\ncompetitive net")
    box(ax, 8.6, 2.5, 2.2, 1.3, "Segment table\nmeans, counts,\nplain-language names")
    arrow(ax, 2.3, 3.15, 3.0, 3.15)
    arrow(ax, 5.0, 3.35, 5.7, 4.8)
    arrow(ax, 5.0, 3.15, 5.7, 3.2)
    arrow(ax, 5.0, 2.9, 5.7, 1.35)
    arrow(ax, 7.9, 3.2, 8.6, 3.15)
    arrow(ax, 7.9, 4.8, 8.7, 3.7)
    save(fig, "fig_architecture.png")


def class_diagram():
    fig, ax = plt.subplots(figsize=(12.2, 7.6))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    ax.set_title("UML class diagram — StudySegment", fontsize=13, fontweight="bold", color=NAVY, pad=8)
    class_box(ax, 0.25, 5.15, 3.5, "StudentTable",
              ["+ ids: list", "+ features: ndarray", "+ planted: list | hidden"],
              ["+ load_csv()", "+ feature_matrix()"])
    class_box(ax, 4.15, 5.35, 3.4, "Standardiser",
              ["+ means: ndarray", "+ scales: ndarray"],
              ["+ fit_transform()", "+ inverse()"])
    class_box(ax, 8.0, 4.9, 3.85, "SegmentProfile",
              ["+ cluster: int", "+ count: int", "+ means: dict", "+ name: str"],
              ["+ from_labels()", "+ name_clusters()"])
    class_box(ax, 0.25, 2.45, 2.85, "KMeansRun",
              ["+ k: int", "+ centres: ndarray", "+ inertia: float"],
              ["+ fit_sklearn()", "+ fit_numpy()"])
    class_box(ax, 3.3, 2.45, 2.9, "LinkageRun",
              ["+ method: str", "+ labels: ndarray"],
              ["+ agglomerative()", "+ dendrogram()"])
    class_box(ax, 6.4, 2.7, 2.55, "PcaRun",
              ["+ ratios: list", "+ n95: int"],
              ["+ fit()", "+ reconstruct()"])
    class_box(ax, 9.15, 2.45, 2.75, "MixtureRun",
              ["+ weights: list", "+ proba: ndarray"],
              ["+ fit()", "+ sure_and_split()"])
    class_box(ax, 3.3, 0.2, 5.6, "StudyPipeline",
              ["+ table: StudentTable", "+ scaled: ndarray"],
              ["+ choose_k()", "+ run_all()", "+ write_metrics()"])
    save(fig, "fig_class.png")


def use_case():
    fig, ax = plt.subplots(figsize=(10.6, 6.6))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.set_title("Use case diagram", fontsize=13, fontweight="bold", color=NAVY, pad=8)
    ax.add_patch(FancyBboxPatch((2.3, 0.4), 6.0, 5.7, boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor="white", edgecolor=NAVY, lw=1.3))
    ax.text(5.3, 5.8, "StudySegment", ha="center", va="center", fontsize=10,
            fontweight="bold", color=NAVY)
    cases = [
        (3.5, 4.9, "UC-01  Load the student table"),
        (6.9, 4.9, "UC-02  Scale the six features"),
        (3.5, 3.7, "UC-03  Choose K"),
        (6.9, 3.7, "UC-04  Run K-means"),
        (3.5, 2.5, "UC-05  Compare linkages"),
        (6.9, 2.5, "UC-06  Reduce with PCA"),
        (3.5, 1.3, "UC-07  Train the SOM"),
        (6.9, 1.3, "UC-08  Fit the mixture model"),
    ]
    for x, y, text in cases:
        ax.add_patch(FancyBboxPatch((x - 1.35, y - 0.32), 2.7, 0.64,
                                    boxstyle="round,pad=0.02,rounding_size=0.3",
                                    facecolor=LIGHT, edgecolor=TEAL, lw=1.0))
        ax.text(x, y, text, ha="center", va="center", fontsize=7.4, color=INK)
    ax.add_patch(Circle((0.85, 3.3), 0.28, facecolor=NAVY, edgecolor=NAVY))
    ax.plot([0.85, 0.85], [3.58, 4.15], color=NAVY, lw=1.2)
    ax.plot([0.55, 1.15], [4.15, 4.15], color=NAVY, lw=1.2)
    ax.plot([0.7, 1.0], [4.15, 4.55], color=NAVY, lw=1.2)
    ax.plot([1.0, 0.7], [4.15, 4.55], color=NAVY, lw=1.2)
    ax.text(0.85, 2.55, "Analyst\n(student)", ha="center", va="top", fontsize=8, color=INK)
    for y in (4.9, 3.7, 2.5, 1.3):
        ax.plot([1.3, 2.15], [3.3, y], color=EDGE, lw=0.7)
    save(fig, "fig_usecase.png")


def activity_cluster():
    fig, ax = plt.subplots(figsize=(6.2, 8.2))
    ax.set_xlim(0, 6.2)
    ax.set_ylim(0, 8.2)
    ax.axis("off")
    ax.set_title("Activity: from CSV to segment table", fontsize=12, fontweight="bold", color=NAVY)
    steps = [
        (6.9, "Start", LIGHT),
        (5.9, "Read students.csv", "white"),
        (4.9, "Drop planted_group\nfrom the feature matrix", "white"),
        (3.85, "Standardise the six columns", "white"),
        (2.8, "Search K = 2..8\nkeep the best silhouette", "white"),
        (1.7, "Fit K-means and write\nmeans in original units", "white"),
        (0.55, "Stop", LIGHT),
    ]
    for y, text, fc in steps:
        h = 0.7 if "\n" in text else 0.55
        box(ax, 1.3, y, 3.6, h, text, fc=fc, size=8)
    for y1, y2 in ((6.9, 6.45), (5.9, 5.55), (4.9, 4.55), (3.85, 3.5), (2.8, 2.4)):
        arrow(ax, 3.1, y1, 3.1, y2)
    arrow(ax, 3.1, 1.7, 3.1, 1.15)
    save(fig, "fig_activity_cluster.png")


def activity_compare():
    fig, ax = plt.subplots(figsize=(8.4, 6.4))
    ax.set_xlim(0, 8.4)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("Activity: hard label versus mixture probability", fontsize=12,
                 fontweight="bold", color=NAVY)
    box(ax, 2.6, 5.4, 3.2, 0.6, "Take one scaled student row", fc=LIGHT)
    box(ax, 0.4, 3.6, 3.3, 0.9, "K-means\nassign the nearest centre\none integer label")
    box(ax, 4.7, 3.6, 3.3, 0.9, "Gaussian mixture\nE-step responsibilities\nfour probabilities")
    box(ax, 2.5, 1.9, 3.4, 0.9, "If the top probability is near 1,\nthe hard label is enough")
    box(ax, 2.5, 0.45, 3.4, 0.9, "If two probabilities share\nthe row, keep both numbers", fc="#F8EBD9", ec=GOLD)
    arrow(ax, 3.5, 5.4, 2.05, 4.5)
    arrow(ax, 4.9, 5.4, 6.35, 4.5)
    arrow(ax, 2.05, 3.6, 3.6, 2.8)
    arrow(ax, 6.35, 3.6, 4.8, 2.8)
    arrow(ax, 4.2, 1.9, 4.2, 1.35)
    save(fig, "fig_activity_gmm.png")


if __name__ == "__main__":
    architecture()
    class_diagram()
    use_case()
    activity_cluster()
    activity_compare()
