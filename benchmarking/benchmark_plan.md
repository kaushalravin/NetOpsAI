# NetOpsAI — Benchmark Plan
**Date:** 2026-10-21  
**Phase:** 2 — Experimental Design

---

## Experiments and Rationale

### Experiment 1: XGBoost IDS Performance (Primary)
- **Research question:** How accurately does the deployed XGBoost model distinguish attack from benign flows on the CICIDS2017 evaluation set?
- **Source:** `server/models/xgboost_ids_v3_grouped_metadata.json` (pre-computed)
- **Metrics:** Accuracy, precision, recall, F1 (attack class), FPR, confusion matrix
- **Script:** `benchmarking/scripts/benchmark_xgboost.py`
- **Output:** `benchmarking/results/xgboost_metrics.json`, `benchmarking/results/xgboost_classification_report.csv`
- **Figures:** Confusion matrix heatmap, per-class bar chart (precision/recall/F1)

### Experiment 2: Feature Extraction Latency
- **Research question:** How does feature extraction time scale with flow size?
- **Method:** Mock FlowState objects with 10, 50, 100, 200, 500, 1000, 2000 packets; time `extract_features()` over 100 trials each.
- **Script:** `benchmarking/scripts/benchmark_monitoring.py`
- **Output:** `benchmarking/results/monitoring_results.csv`
- **Figure:** Extraction time vs. packet count (scatter + trend)

### Experiment 3: Agentic Diagnosis Scenarios
- **Research question:** What tool selection sequence does the agent follow for each scenario, and what severity/confidence does it produce?
- **Scenarios:**
  1. Healthy host (ping: success, low latency, no loss)
  2. Unreachable host (ping: failure, port: failure) 
  3. ICMP-filtered host (ping: failure, port: success)
  4. High-latency path (ping: success, 200 ms avg latency)
  5. DNS failure (hostname target, DNS: failure)
  6. IDS-flagged flow (flow_id present with ids_prediction=ATTACK)
- **Method:** Offline simulation with mocked tool executors; record tool sequences, severities, evidence
- **Script:** `benchmarking/scripts/benchmark_agent.py`
- **Output:** `benchmarking/results/agent_scenarios.json`, `benchmarking/results/agent_metrics.json`
- **Figure:** Scenario outcome summary table

### Experiment 4: Monitoring Throughput (Historical Baseline Reference)
- **Source:** Old paper measurements (cannot be re-run in benchmarking context without elevated privileges)
- **Values:** ~2,800 pkt/s capture rate; 90,564 packets; 14,935 flows; 32.2 s window
- **Treatment:** Reported as prior-version baseline. Not a new measurement.

---

## Figures for Paper (target: 2–3 figures)

1. **Figure 1: XGBoost confusion matrix** — normalized heatmap with BENIGN/ATTACK labels
2. **Figure 2: Per-class precision/recall/F1 bar chart**  
3. **Figure 3: Feature extraction latency vs. packet count** — matches old paper Fig.(b)

Optional (benchmarking folder only, not in paper):
- Feature importance bar chart (top 10)
- Agent scenario outcome table

---

## Integrity Rules

- All results derived from saved metadata or reproducible code only
- No values manually adjusted or invented
- Historical baseline explicitly labelled as such
- Agent evaluation uses predefined scenarios with fixed inputs
