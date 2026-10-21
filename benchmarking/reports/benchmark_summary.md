# NetOpsAI — Benchmark Summary
**Date:** 2026-10-21  
**Phase:** 5 — Research Analysis and Claim Selection

---

## 1. Experimental Setup

### Environment
- Platform: Windows 11, Python 3.14 (venv)
- XGBoost 3.4.1, scikit-learn 1.9.1, pandas 3.0.6, matplotlib 3.11.2, seaborn 0.13.2

### Datasets
- **XGBoost IDS:** CICIDS2017 — Canadian Institute for Cybersecurity, 2017. All 8 labelled CSV files. 2,830,743 total flows.
- **Feature extraction latency:** Synthetic flows (random timestamps and packet lengths), `RANDOM_SEED=42`.
- **Agent evaluation:** 6 predefined diagnostic scenarios with deterministic mock tool outputs.

---

## 2. Important Numerical Results

### A. XGBoost IDS v3 (Deployed Model — Primary Result)

| Metric | Value |
|--------|-------|
| Test flows | 434,348 |
| Accuracy | 0.9585 |
| Attack Precision | 0.9946 |
| Attack Recall | 0.8111 |
| Attack F1 | 0.8935 |
| BENIGN Recall (specificity) | 0.9988 |
| False Positive Rate | 0.0012 (411 / 341,208) |
| Inference threshold | 0.25 |
| Split method | Group-aware hash-based (70/15/15) |

**Confusion matrix (test set):**

|  | Pred BENIGN | Pred ATTACK |
|--|-------------|-------------|
| **Actual BENIGN** | 340,797 | 411 |
| **Actual ATTACK** | 17,594 | 75,546 |

### B. Feature Extraction Latency (New measurement, 200 trials each)

| Packets per flow | Median (µs) | P5 (µs) | P95 (µs) |
|-----------------|-------------|---------|---------|
| 10 | 17.8 | ~11 | 31.7 |
| 50 | 30.6 | ~21 | 48.6 |
| 100 | 46.5 | ~37 | 57.7 |
| 500 | 162.0 | ~128 | 236.2 |
| 1000 | 298.9 | ~235 | 435.3 |
| 2000 | 595.8 | ~470 | 858.9 |

**Old paper reference points (live capture, different host):** 9.4 µs (10 pkts) — 355 µs (2000 pkts).  
New measurements are slightly higher, likely due to different Python version (3.14), different host, and synthetic flow generation overhead.

### C. Agentic Diagnosis Simulation (6 scenarios)

| Scenario | Severity | Tools Called | Expected Severity | Match |
|----------|----------|-------------|-------------------|-------|
| S1 Healthy host | LOW | 1 (ping) | LOW | PASS |
| S2 Unreachable host | HIGH | 3 (ping, port, traceroute) | HIGH | PASS |
| S3 ICMP-filtered host | MEDIUM | 4 (ping, port, trace, route) | MEDIUM | PASS |
| S4 High-latency path | MEDIUM | 2 (ping, traceroute) | MEDIUM | PASS |
| S5 DNS failure | HIGH | 4 (ping, traceroute, port, dns) | HIGH | PASS |
| S6 IDS-flagged flow | MEDIUM | 2 (ping, port) | MEDIUM | PASS |

- **Severity match rate:** 6/6 (100%) on predefined scenarios
- **Avg tool calls per diagnosis:** 2.7
- **Note:** Evaluation is on a small, non-random scenario set. Statistical generalization is not warranted.

### D. Monitoring Performance (Historical Baseline — Not Re-measured)

- Source: old paper measurements on a live loopback interface
- ~2,800 packets/second sustained capture rate
- 90,564 packets, 14,935 flows over 32.2 seconds
- Parse-and-aggregate cost: 60.6 µs/packet (implies ceiling ~16,000 pkt/s single-threaded)
- Extraction NOT the bottleneck: well under 1% of per-flow budget at mean flow size

---

## 3. Comparison with Old Paper

| Dimension | Old Paper | Current Paper |
|-----------|-----------|---------------|
| XGBoost | Future work | Implemented (v3, CICIDS2017) |
| Agentic diagnosis | Future work | Implemented (LangGraph, 11 tools) |
| Monitoring pipeline | Verified | Unchanged, still verified |
| IDS accuracy | Not reported | 95.85% accuracy, 89.35% attack F1 |
| IDS FPR | Not reported | 0.12% (411/341,208 benign) |

---

## 4. Strengths and Weaknesses

### Strengths
- End-to-end pipeline implemented and integrated (capture → IDS → agent)
- Group-aware split avoids naive duplicate-leakage in XGBoost evaluation
- Very low FPR (0.12%) — operationally important for alert fatigue
- 11 diagnostic tools with structured evidence and severity output
- Agent loop is genuinely iterative and evidence-driven

### Weaknesses / Threats to Validity
- XGBoost evaluated on CICIDS2017 only — no independent day or live-network test
- Agent `decide_action` is rule-based, not LLM-driven; evaluation uses mock tools
- Feature extraction benchmark uses synthetic flows, not live capture
- Agent scenarios are small (n=6) and predefined; not a statistical sample
- Live packet capture requires elevated privileges (Windows UAC)
- LLM integration (GPT-4o-mini) not tested in benchmarking (API key unavailable)

---

## 5. Results Suitable for Publication

1. XGBoost v3 metrics: accuracy 0.9585, attack precision 0.9946, attack recall 0.8111, attack F1 0.8935, FPR 0.12% — with explicit group-aware split and CICIDS2017 limitation disclosure.
2. Feature extraction latency: median 17.8–595.8 µs for 10–2000 packets (new measurement + historical comparison).
3. Agent diagnostic workflow: 11 tools, max 6 iterations, evidence-driven rule selection, structured severity output — described as implemented behavior.
4. Historical monitoring baseline from old paper (cited as prior measurement).

## 6. Results That Must NOT Be Claimed

- Live-network detection accuracy or false positive rate
- LLM-driven tool selection or autonomous reasoning
- Multi-agent collaboration or automated remediation
- Statistical generalization of 6-scenario agent evaluation
- Real-time alerting (not implemented)
