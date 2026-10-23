"""
generate_figures.py
===================
Purpose: Regenerate all publication figures for the NetOpsAI IEEE paper
         from saved benchmark results (CSV/JSON). Run this after the benchmarks
         to reproduce all paper figures from scratch.

Usage:
    cd <repo_root>
    python benchmarking/scripts/generate_figures.py

Outputs (PNG + PDF, 300 dpi):
    benchmarking/figures/confusion_matrix.{png,pdf}
    benchmarking/figures/per_class_metrics.{png,pdf}
    benchmarking/figures/extraction_latency.{png,pdf}
    benchmarking/figures/feature_importance.{png,pdf}   (extra, not in paper)
    paper/figures/  -- copies of the three paper figures
"""

import json
import shutil
from pathlib import Path

# pyrefly: ignore[missing-import]
import matplotlib
matplotlib.use("Agg")
# pyrefly: ignore[missing-import]
import matplotlib.pyplot as plt
# pyrefly: ignore[missing-import]
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import seaborn as sns

# ── Paths ─────────────────────────────────────────────────────────────────────
REPO      = Path(__file__).resolve().parents[2]
RESULTS   = REPO / "benchmarking" / "results"
FIG_DIR   = REPO / "benchmarking" / "figures"
PAPER_FIG = REPO / "paper" / "figures"
MODEL_DIR = REPO / "server" / "models"

FIG_DIR.mkdir(parents=True, exist_ok=True)
PAPER_FIG.mkdir(parents=True, exist_ok=True)

# ── Shared style ──────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7,
    "figure.dpi": 150,
})

def save(fig, stem):
    for ext in ("png", "pdf"):
        p = FIG_DIR / f"{stem}.{ext}"
        fig.savefig(p, dpi=300, bbox_inches="tight")
        print(f"  Saved {p.name}")
    plt.close(fig)

# ── Figure 1: Confusion matrix ────────────────────────────────────────────────
print("Figure 1: Confusion matrix")
metrics = json.loads((RESULTS / "xgboost_metrics.json").read_text())
cm_d    = metrics["confusion_matrix"]
tn, fp, fn, tp = cm_d["true_benign"], cm_d["false_positive"], \
                  cm_d["false_negative"], cm_d["true_attack"]

cm_arr  = np.array([[tn, fp], [fn, tp]])
cm_norm = cm_arr / cm_arr.sum(axis=1, keepdims=True)

fig, ax = plt.subplots(figsize=(4.0, 3.2))
sns.heatmap(cm_norm * 100, annot=False, cmap="Blues",
            xticklabels=["BENIGN", "ATTACK"],
            yticklabels=["BENIGN", "ATTACK"],
            linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Row %"}, ax=ax)

for i in range(2):
    for j in range(2):
        v_raw  = cm_arr[i, j]
        v_norm = cm_norm[i, j] * 100
        color  = "white" if v_norm > 55 else "black"
        ax.text(j + 0.5, i + 0.5, f"{v_raw:,}\n({v_norm:.1f}%)",
                ha="center", va="center", fontsize=8,
                color=color, fontweight="bold")

ax.set_xlabel("Predicted Label")
ax.set_ylabel("True Label")
ax.set_title("XGBoost IDS v3 — Confusion Matrix\n"
             "(CICIDS2017 Group-Aware Test Set, $n$=434,348)", pad=6)
fig.tight_layout()
save(fig, "confusion_matrix")

# ── Figure 2: Per-class precision / recall / F1 ───────────────────────────────
print("Figure 2: Per-class metrics")
b  = metrics["benign"]
a  = metrics["attack"]

classes    = ["BENIGN", "ATTACK"]
precisions = [b["precision"], a["precision"]]
recalls    = [b["recall"],    a["recall"]]
f1s        = [b["f1"],        a["f1"]]

x   = np.arange(len(classes))
w   = 0.25
fig, ax = plt.subplots(figsize=(4.5, 3.0))

bp = ax.bar(x - w, precisions, w, label="Precision", color="#2196F3",
            edgecolor="white", linewidth=0.5)
br = ax.bar(x,     recalls,    w, label="Recall",    color="#4CAF50",
            edgecolor="white", linewidth=0.5)
bf = ax.bar(x + w, f1s,        w, label="F1-Score",  color="#FF9800",
            edgecolor="white", linewidth=0.5)

for bars in (bp, br, bf):
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.004,
                f"{h:.3f}", ha="center", va="bottom", fontsize=6.5)

ax.set_xticks(x)
ax.set_xticklabels(classes)
ax.set_ylabel("Score")
ax.set_ylim(0, 1.09)
ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
ax.legend(loc="lower right", framealpha=0.9)
ax.set_title("Per-Class Precision, Recall, and F1 — XGBoost IDS v3", pad=6)
ax.set_xlabel("Class")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
save(fig, "per_class_metrics")

# ── Figure 3: Feature-extraction latency ─────────────────────────────────────
print("Figure 3: Extraction latency")
df  = pd.read_csv(RESULTS / "monitoring_results.csv")
xs  = df["n_packets"].values
med = df["median_us"].values
p5  = df["p5_us"].values
p95 = df["p95_us"].values

fig, ax = plt.subplots(figsize=(4.5, 3.2))
ax.fill_between(xs, p5, p95, alpha=0.2, color="#2196F3", label="P5–P95 range")
ax.plot(xs, med, "o-", color="#2196F3", lw=1.5, ms=4, label="Median latency (new)")
ax.plot([10, 2000], [9.4, 355], "s--", color="#FF5722", lw=1.0, ms=4,
        label="Prior measurement")

ax.set_xscale("log")
ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
ax.xaxis.set_minor_formatter(ticker.NullFormatter())
ax.set_xlabel("Packets per flow")
ax.set_ylabel("Extraction latency (µs)")
ax.set_title("Feature Extraction Latency vs. Flow Size", pad=6)
ax.legend(loc="upper left", framealpha=0.9)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
save(fig, "extraction_latency")

# ── Extra: Feature importance (not in paper, benchmarking only) ───────────────
imp_path = MODEL_DIR / "feature_importance_v2.csv"
if imp_path.is_file():
    print("Extra: Feature importance")
    imp_df = pd.read_csv(imp_path).sort_values("importance", ascending=True).tail(10)
    fig, ax = plt.subplots(figsize=(5, 3.5))
    ax.barh(imp_df["feature"], imp_df["importance"], color="#2196F3",
            edgecolor="white", linewidth=0.5)
    ax.set_xlabel("Importance (gain)")
    ax.set_title("Top-10 Feature Importances — XGBoost v2", pad=6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    save(fig, "feature_importance")

# ── Copy paper figures ────────────────────────────────────────────────────────
print("\nCopying paper figures...")
for stem in ("confusion_matrix", "per_class_metrics", "extraction_latency"):
    for ext in ("pdf", "png"):
        src = FIG_DIR / f"{stem}.{ext}"
        dst = PAPER_FIG / f"{stem}.{ext}"
        if src.is_file():
            shutil.copy2(src, dst)
            print(f"  Copied {dst.name}")

print("\nAll figures generated and copied.")
