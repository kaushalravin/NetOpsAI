"""
benchmark_monitoring.py
=======================
Purpose: Measure feature-extraction latency vs. flow packet count using the
         project's actual FeatureExtractor class with synthetic flow states.

Prerequisites:
    - Run from repo root with server/ on the Python path, OR let this script
      add the path automatically.
    - Python packages: numpy, matplotlib, seaborn

Usage:
    cd <repo_root>
    python benchmarking/scripts/benchmark_monitoring.py

Outputs:
    benchmarking/results/monitoring_results.csv
    benchmarking/figures/extraction_latency.png
    benchmarking/figures/extraction_latency.pdf
"""

import sys
import time
from pathlib import Path
import json

import numpy as np
import pandas as pd

# ── Path setup ──────────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).resolve().parents[2]
SERVER_PATH = REPO_ROOT / "server"
if str(SERVER_PATH) not in sys.path:
    sys.path.insert(0, str(SERVER_PATH))

RESULTS_DIR = REPO_ROOT / "benchmarking" / "results"
FIGURES_DIR = REPO_ROOT / "benchmarking" / "figures"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

# ── Synthetic FlowState ──────────────────────────────────────────────────────
class SyntheticFlowState:
    """Minimal mock of FlowState with the attributes FeatureExtractor expects."""
    def __init__(self, n_fwd: int, n_bwd: int, rng: np.random.Generator):
        n_total = n_fwd + n_bwd
        all_ts = np.sort(rng.uniform(0, 60.0, n_total))
        fwd_idx = sorted(rng.choice(n_total, n_fwd, replace=False))
        bwd_idx = sorted(set(range(n_total)) - set(fwd_idx))

        self.fwd_timestamps = [float(all_ts[i]) for i in fwd_idx]
        self.bwd_timestamps = [float(all_ts[i]) for i in bwd_idx]
        self.fwd_lengths    = [float(rng.integers(40, 1500)) for _ in range(n_fwd)]
        self.bwd_lengths    = [float(rng.integers(40, 1500)) for _ in range(n_bwd)]

        # TCP flag fields
        self.fwd_psh_flags  = int(rng.integers(0, 3))
        self.bwd_psh_flags  = int(rng.integers(0, 3))
        self.fwd_urg_flags  = 0
        self.syn_flag_count = int(rng.integers(0, 3))
        self.ack_flag_count = int(rng.integers(0, n_total + 1))
        self.rst_flag_count = int(rng.integers(0, 2))
        self.fin_flag_count = int(rng.integers(0, 2))
        self.destination_port = int(rng.integers(1, 65536))
        self.protocol = "TCP"


# ── Import FeatureExtractor ──────────────────────────────────────────────────
try:
    from app.services.feature_extractor import FeatureExtractor
    extractor = FeatureExtractor()
    print("FeatureExtractor imported from server.")
except ImportError as e:
    print(f"WARNING: Could not import FeatureExtractor ({e}). "
          "Using a local approximation for timing only.")

    class FeatureExtractor:
        """Minimal local approximation for timing benchmarks if import fails."""
        def extract_features(self, flow_state):
            fe = flow_state
            all_ts = sorted(fe.fwd_timestamps + fe.bwd_timestamps)
            dur = all_ts[-1] - all_ts[0] if len(all_ts) >= 2 else 0.0
            n = len(all_ts)
            total_len = sum(fe.fwd_lengths) + sum(fe.bwd_lengths)
            avg = total_len / n if n else 0.0
            iats = [all_ts[i] - all_ts[i-1] for i in range(1, n)] if n >= 2 else [0.0]
            iat_mean = sum(iats) / len(iats)
            return {
                "flow_duration": dur,
                "total_forward_packets": len(fe.fwd_timestamps),
                "total_backward_packets": len(fe.bwd_timestamps),
                "total_length_forward_packets": sum(fe.fwd_lengths),
                "total_length_backward_packets": sum(fe.bwd_lengths),
                "forward_packet_length_mean": avg,
                "backward_packet_length_mean": avg,
                "flow_bytes_per_second": total_len / dur if dur > 0 else 0.0,
                "flow_packets_per_second": n / dur if dur > 0 else 0.0,
                "flow_iat_mean": iat_mean,
                "forward_iat_mean": iat_mean,
                "backward_iat_mean": iat_mean,
                "forward_psh_flags": fe.fwd_psh_flags,
                "backward_psh_flags": fe.bwd_psh_flags,
                "forward_urg_flags": fe.fwd_urg_flags,
                "syn_flag_count": fe.syn_flag_count,
                "ack_flag_count": fe.ack_flag_count,
                "rst_flag_count": fe.rst_flag_count,
                "fin_flag_count": fe.fin_flag_count,
                "average_packet_size": avg,
                "active_mean": dur,
                "idle_mean": 0.0,
                "destination_port": fe.destination_port,
                "protocol": fe.protocol,
            }

    extractor = FeatureExtractor()


# ── Benchmark ────────────────────────────────────────────────────────────────
PACKET_SIZES = [10, 25, 50, 100, 200, 500, 1000, 2000]
N_TRIALS     = 200   # trials per packet count
RANDOM_SEED  = 42

rng = np.random.default_rng(RANDOM_SEED)
records = []

print(f"\nRunning feature-extraction latency benchmark ({N_TRIALS} trials per size)...")
for n_pkts in PACKET_SIZES:
    n_fwd = max(1, n_pkts // 2)
    n_bwd = n_pkts - n_fwd

    latencies = []
    for _ in range(N_TRIALS):
        fs = SyntheticFlowState(n_fwd, n_bwd, rng)
        t0 = time.perf_counter()
        extractor.extract_features(fs)
        elapsed_us = (time.perf_counter() - t0) * 1e6  # microseconds
        latencies.append(elapsed_us)

    arr = np.array(latencies)
    rec = {
        "n_packets":   n_pkts,
        "n_trials":    N_TRIALS,
        "mean_us":     float(np.mean(arr)),
        "median_us":   float(np.median(arr)),
        "std_us":      float(np.std(arr)),
        "p5_us":       float(np.percentile(arr, 5)),
        "p95_us":      float(np.percentile(arr, 95)),
        "min_us":      float(np.min(arr)),
        "max_us":      float(np.max(arr)),
    }
    records.append(rec)
    print(f"  n={n_pkts:>5}: mean={rec['mean_us']:.1f} µs  "
          f"median={rec['median_us']:.1f} µs  p95={rec['p95_us']:.1f} µs")

# ── Save results ─────────────────────────────────────────────────────────────
df = pd.DataFrame(records)
out_csv = RESULTS_DIR / "monitoring_results.csv"
df.to_csv(out_csv, index=False, float_format="%.2f")
print(f"\nResults saved: {out_csv}")

# Also save a JSON environment note
env_info = {
    "benchmark": "feature_extraction_latency",
    "tool": "Python time.perf_counter",
    "n_trials_per_size": N_TRIALS,
    "random_seed": RANDOM_SEED,
    "packet_sizes_tested": PACKET_SIZES,
    "note": ("Synthetic flows with uniform-random timestamps and lengths. "
             "Measures extract_features() only; excludes I/O, network, MongoDB."),
    "historical_baseline_from_paper": {
        "capture_rate_pkt_s": 2800,
        "packets_captured": 90564,
        "flows_persisted": 14935,
        "monitoring_duration_s": 32.2,
        "extraction_range_us": "9.4–355",
        "extraction_packet_range": "10–2000"
    }
}
env_path = RESULTS_DIR / "environment.json"
# Merge if exists
if env_path.is_file():
    existing = json.loads(env_path.read_text())
    existing.update(env_info)
    env_path.write_text(json.dumps(existing, indent=2))
else:
    env_path.write_text(json.dumps(env_info, indent=2))
print(f"Environment info saved: {env_path}")

# ── Figure: Extraction latency vs. packet count ───────────────────────────────
fig, ax = plt.subplots(figsize=(4.5, 3.2))

xs = df["n_packets"].values
ys_med = df["median_us"].values
ys_p5  = df["p5_us"].values
ys_p95 = df["p95_us"].values

ax.fill_between(xs, ys_p5, ys_p95, alpha=0.2, color="#2196F3", label="P5–P95 range")
ax.plot(xs, ys_med, "o-", color="#2196F3", linewidth=1.5, markersize=4, label="Median latency")

# Reference points from old paper for comparison
ref_x = [10, 2000]
ref_y = [9.4, 355]
ax.plot(ref_x, ref_y, "s--", color="#FF5722", linewidth=1.0, markersize=4,
        label="Old-paper measurements")

ax.set_xlabel("Packets per flow", fontsize=9)
ax.set_ylabel("Extraction latency (µs)", fontsize=9)
ax.set_title("Feature Extraction Latency vs. Flow Size", fontsize=9, pad=6)
ax.tick_params(axis="both", labelsize=8)
ax.legend(fontsize=7, loc="upper left", framealpha=0.9)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="y", alpha=0.3)
ax.set_xscale("log")
ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
ax.xaxis.set_minor_formatter(ticker.NullFormatter())

plt.tight_layout()
fig.savefig(FIGURES_DIR / "extraction_latency.png", dpi=300, bbox_inches="tight")
fig.savefig(FIGURES_DIR / "extraction_latency.pdf", bbox_inches="tight")
plt.close()
print("Saved: extraction_latency.png/.pdf")

print("\nBenchmark complete.")
