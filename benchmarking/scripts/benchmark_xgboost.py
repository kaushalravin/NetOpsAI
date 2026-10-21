"""
benchmark_xgboost.py
====================
Purpose: Re-derive and report XGBoost IDS v3 evaluation metrics from the saved
         model metadata. Generates machine-readable results and publication-quality
         figures using the confusion matrix values already computed during training.

Prerequisites:
    - server/models/xgboost_ids_v3_grouped_metadata.json must exist.

Usage:
    cd <repo_root>
    python benchmarking/scripts/benchmark_xgboost.py

Outputs:
    benchmarking/results/xgboost_metrics.json
    benchmarking/results/xgboost_classification_report.csv
    benchmarking/figures/confusion_matrix.png
    benchmarking/figures/confusion_matrix.pdf
    benchmarking/figures/per_class_metrics.png
    benchmarking/figures/per_class_metrics.pdf
"""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import seaborn as sns

# ── Paths ─────────────────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).resolve().parents[2]
METADATA_PATH = REPO_ROOT / "server" / "models" / "xgboost_ids_v3_grouped_metadata.json"
RESULTS_DIR = REPO_ROOT / "benchmarking" / "results"
FIGURES_DIR = REPO_ROOT / "benchmarking" / "figures"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# ── Load metadata ──────────────────────────────────────────────────────────────
if not METADATA_PATH.is_file():
    print(f"ERROR: metadata file not found: {METADATA_PATH}")
    sys.exit(1)

meta = json.loads(METADATA_PATH.read_text())
cm = meta["confusion_matrix"]
metrics = meta["metrics"]

tn = cm["true_benign"]
fp = cm["false_positive"]
fn = cm["false_negative"]
tp = cm["true_attack"]

total_benign_actual = tn + fp
total_attack_actual = fn + tp
total = total_benign_actual + total_attack_actual

# ── Derived metrics ────────────────────────────────────────────────────────────
benign_precision = tn / (tn + fn) if (tn + fn) > 0 else 0.0
benign_recall    = tn / (tn + fp) if (tn + fp) > 0 else 0.0
benign_f1        = (2 * benign_precision * benign_recall
                    / (benign_precision + benign_recall)
                    if (benign_precision + benign_recall) > 0 else 0.0)
benign_support   = total_benign_actual

attack_precision = metrics["attack_precision"]
attack_recall    = metrics["attack_recall"]
attack_f1        = metrics["attack_f1"]
attack_support   = total_attack_actual

accuracy         = metrics["accuracy"]
fpr              = metrics["false_positive_rate"]

# Macro averages
macro_precision  = (benign_precision + attack_precision) / 2
macro_recall     = (benign_recall    + attack_recall   ) / 2
macro_f1         = (benign_f1        + attack_f1        ) / 2

# Weighted averages
weighted_precision = (benign_precision * benign_support + attack_precision * attack_support) / total
weighted_recall    = (benign_recall    * benign_support + attack_recall    * attack_support) / total
weighted_f1        = (benign_f1        * benign_support + attack_f1        * attack_support) / total

# ── Save machine-readable results ──────────────────────────────────────────────
full_metrics = {
    "model_version": meta.get("model_version", "v3_grouped"),
    "dataset": "CICIDS2017 (all 8 CSV files)",
    "split_method": meta.get("split_method", "group-aware hash split"),
    "train_rows": meta["train_rows"],
    "validation_rows": meta.get("validation_rows"),
    "test_rows": meta["test_rows"],
    "confusion_matrix": {
        "true_benign": tn, "false_positive": fp,
        "false_negative": fn, "true_attack": tp
    },
    "accuracy": accuracy,
    "benign": {
        "precision": benign_precision, "recall": benign_recall,
        "f1": benign_f1, "support": benign_support
    },
    "attack": {
        "precision": attack_precision, "recall": attack_recall,
        "f1": attack_f1, "support": attack_support
    },
    "macro_avg": {"precision": macro_precision, "recall": macro_recall, "f1": macro_f1},
    "weighted_avg": {"precision": weighted_precision, "recall": weighted_recall, "f1": weighted_f1},
    "false_positive_rate": fpr,
    "inference_threshold": 0.25,
    "limitation": meta.get("limitation", "")
}

out_json = RESULTS_DIR / "xgboost_metrics.json"
out_json.write_text(json.dumps(full_metrics, indent=2))
print(f"Metrics saved: {out_json}")

# Classification report CSV
report_rows = [
    {"class": "BENIGN", "precision": benign_precision, "recall": benign_recall,
     "f1": benign_f1, "support": benign_support},
    {"class": "ATTACK", "precision": attack_precision, "recall": attack_recall,
     "f1": attack_f1, "support": attack_support},
    {"class": "macro avg", "precision": macro_precision, "recall": macro_recall,
     "f1": macro_f1, "support": total},
    {"class": "weighted avg", "precision": weighted_precision, "recall": weighted_recall,
     "f1": weighted_f1, "support": total},
]
report_df = pd.DataFrame(report_rows)
out_csv = RESULTS_DIR / "xgboost_classification_report.csv"
report_df.to_csv(out_csv, index=False, float_format="%.4f")
print(f"Classification report saved: {out_csv}")

# ── Figure 1: Confusion Matrix Heatmap ────────────────────────────────────────
cm_array = np.array([[tn, fp], [fn, tp]])
cm_norm  = cm_array / cm_array.sum(axis=1, keepdims=True)

fig, ax = plt.subplots(figsize=(4.0, 3.2))
sns.heatmap(
    cm_norm * 100,
    annot=False,
    fmt=".1f",
    cmap="Blues",
    xticklabels=["BENIGN", "ATTACK"],
    yticklabels=["BENIGN", "ATTACK"],
    linewidths=0.5,
    linecolor="white",
    cbar_kws={"label": "Row %"},
    ax=ax,
)

# Add text annotations
for i in range(2):
    for j in range(2):
        raw_val = cm_array[i, j]
        norm_val = cm_norm[i, j] * 100
        label = f"{raw_val:,}\n({norm_val:.1f}%)"
        color = "white" if norm_val > 55 else "black"
        ax.text(j + 0.5, i + 0.5, label,
                ha="center", va="center", fontsize=8,
                color=color, fontweight="bold")

ax.set_xlabel("Predicted Label", fontsize=9)
ax.set_ylabel("True Label", fontsize=9)
ax.tick_params(axis="both", labelsize=8)
ax.set_title("XGBoost IDS v3 — Confusion Matrix\n(CICIDS2017 Group-Aware Test Set, n=434,348)",
             fontsize=8, pad=6)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "confusion_matrix.png", dpi=300, bbox_inches="tight")
fig.savefig(FIGURES_DIR / "confusion_matrix.pdf", bbox_inches="tight")
plt.close()
print("Saved: confusion_matrix.png/.pdf")

# ── Figure 2: Per-Class Precision / Recall / F1 Bar Chart ────────────────────
classes    = ["BENIGN", "ATTACK"]
precisions = [benign_precision, attack_precision]
recalls    = [benign_recall,    attack_recall]
f1s        = [benign_f1,        attack_f1]

x   = np.arange(len(classes))
w   = 0.25
fig, ax = plt.subplots(figsize=(4.5, 3.0))

bars_p = ax.bar(x - w,   precisions, w, label="Precision", color="#2196F3", edgecolor="white", linewidth=0.5)
bars_r = ax.bar(x,       recalls,    w, label="Recall",    color="#4CAF50", edgecolor="white", linewidth=0.5)
bars_f = ax.bar(x + w,   f1s,        w, label="F1-Score",  color="#FF9800", edgecolor="white", linewidth=0.5)

def label_bars(bars):
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.005,
                f"{h:.3f}", ha="center", va="bottom", fontsize=6.5)

label_bars(bars_p)
label_bars(bars_r)
label_bars(bars_f)

ax.set_xticks(x)
ax.set_xticklabels(classes, fontsize=9)
ax.set_ylabel("Score", fontsize=9)
ax.set_ylim(0, 1.08)
ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
ax.tick_params(axis="y", labelsize=8)
ax.legend(fontsize=7, loc="lower right", framealpha=0.9)
ax.set_title("Per-Class Precision, Recall, and F1 — XGBoost IDS v3", fontsize=8, pad=6)
ax.set_xlabel("Class", fontsize=9)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "per_class_metrics.png", dpi=300, bbox_inches="tight")
fig.savefig(FIGURES_DIR / "per_class_metrics.pdf", bbox_inches="tight")
plt.close()
print("Saved: per_class_metrics.png/.pdf")

# ── Console summary ────────────────────────────────────────────────────────────
print("\n========== XGBoost IDS v3 Evaluation Results ==========")
print(f"Dataset : CICIDS2017 (all 8 days), group-aware split")
print(f"Test set: {total:,} flows ({total_benign_actual:,} benign, {total_attack_actual:,} attack)")
print(f"")
print(f"Accuracy         : {accuracy:.4f}")
print(f"Attack Precision : {attack_precision:.4f}")
print(f"Attack Recall    : {attack_recall:.4f}")
print(f"Attack F1        : {attack_f1:.4f}")
print(f"False Positive Rate: {fpr:.4f}")
print(f"")
print(f"Confusion matrix:")
print(f"                 Predicted BENIGN   Predicted ATTACK")
print(f"Actual BENIGN      {tn:>12,}        {fp:>12,}")
print(f"Actual ATTACK      {fn:>12,}        {tp:>12,}")
print(f"=========================================================")
