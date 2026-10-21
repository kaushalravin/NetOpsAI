# NetOpsAI — Implementation Audit
**Date:** 2026-10-21  
**Auditor:** Antigravity (automated code inspection)  
**Purpose:** Phase 1 deliverable — verified architecture and component inventory

---

## 1. Verified Architecture

The actual implemented pipeline is:

```
Packet capture (Scapy) → bidirectional flow aggregation → 24-feature extraction
→ MongoDB persistence → XGBoost v3 inference + IDS alert annotation
→ FastAPI REST surface → React dashboard
→ Administrator-triggered agentic diagnosis (LangGraph workflow) → structured findings
```

This matches the intended pipeline stated in `ieee.md`, with all stages implemented.

---

## 2. Component-to-File Mapping

### A. Network Monitoring and Flow Aggregation

| Component | File |
|-----------|------|
| Interface discovery | `server/app/services/monitoring_service.py` |
| Packet capture (Scapy) | `server/app/services/scapy_service.py` |
| Flow aggregation & lifecycle | `server/app/services/flow_manager.py` |
| 24-feature extraction | `server/app/services/feature_extractor.py` |
| MongoDB persistence | `server/app/database/` |
| API routes | `server/app/api/routes/` |
| React dashboard | `client/src/` |

### B. XGBoost Intrusion Detection

| Component | File |
|-----------|------|
| Training script v1 (Wednesday only) | `server/train_xgboost.py` |
| Training script v2 (Wed + Thu) | `server/train_xgboost_v2.py` |
| **Deployed model v3** | `server/models/xgboost_ids_v3_grouped.joblib` |
| Deployed model metadata | `server/models/xgboost_ids_v3_grouped_metadata.json` |
| IDS inference service | `server/app/services/ids_inference.py` |
| Feature importance (v2) | `server/models/feature_importance_v2.csv` |

### C. Agentic AI Network Diagnosis

| Component | File |
|-----------|------|
| LangGraph workflow graph | `server/app/agent/graph.py` |
| Agent state schema | `server/app/agent/state.py` |
| Tool registry | `server/app/agent/tool_registry.py` |
| Diagnosis service | `server/app/services/diagnosis_service.py` |
| Diagnosis API route | `server/app/api/routes/diagnosis.py` |
| Agent tools (11) | `server/app/agent/tools/*.py` |

---

## 3. Actual Implemented Capabilities

### A. Network Monitoring

- Scapy-based background thread capture; API never blocks on sniff loop.
- Protocol parsing: IPv4, IPv6, ARP with TCP, UDP, ICMP. Tolerant of malformed packets.
- Bidirectional flow key: canonical 5-tuple (min_ip, max_ip, min_port, max_port, protocol).
- Flow termination: TCP FIN/RST + inactivity timeout (default 30 s).
- **24-feature extraction confirmed.** Features: flow_duration, total_forward_packets, total_backward_packets, total_length_forward_packets, total_length_backward_packets, forward_packet_length_mean, backward_packet_length_mean, flow_bytes_per_second, flow_packets_per_second, flow_iat_mean, forward_iat_mean, backward_iat_mean, forward_psh_flags, backward_psh_flags, forward_urg_flags, syn_flag_count, ack_flag_count, rst_flag_count, fin_flag_count, average_packet_size, active_mean, idle_mean, destination_port, protocol.
  - Note: IDS model uses 23 numerical features (excludes protocol string).
- MongoDB: one document per completed flow in `network_security.network_logs`.
- 11 REST endpoints verified.

### B. XGBoost IDS

- Dataset: CICIDS2017 (full 8-day dataset for deployed v3 model)
- Binary classification: BENIGN (0) vs. ATTACK (1, all other labels)
- Features: 23 numerical features
- Preprocessing: negative/inf → NaN; median imputation (training-only); time features µs→s
- **Deployed model: v3_grouped** — Group-aware hash-based split (70/15/15). Flows with identical feature vectors kept in same partition to prevent duplicate-leakage.

#### Verified v3 Metrics (from `xgboost_ids_v3_grouped_metadata.json`):
- Training rows: 1,976,341
- Test rows: 434,348
- Accuracy: 0.9585
- Attack Precision: 0.9946
- Attack Recall: 0.8111
- Attack F1: 0.8935
- False Positive Rate: 0.0012 (FP=411 out of 341,208 actual benign)

#### Evaluation Methodology Note:
- v1 (0.9986 accuracy): Random stratified split, Wednesday only — likely inflated by correlated duplicates.
- v2 (0.9964 accuracy): Random stratified split, 2 days — same limitation.
- **v3 (0.9585 accuracy): Group-aware split — best methodology, primary result for paper.**

### C. Agentic AI Diagnosis

- Framework: LangGraph StateGraph with 4 nodes.
- LLM: Configurable (OpenAI gpt-4o-mini / Ollama). API key not exposed.
- **CRITICAL FINDING: `decide_action` node is rule-based Python logic, NOT LLM-driven tool selection.** The LLM is configured but `graph.py` makes no LLM API calls for tool selection.
- Iterative: YES — graph loops `execute_tool → decide_action` up to MAX_DIAGNOSIS_STEPS (default 6).
- 11 diagnostic tools: ping, traceroute, DNS lookup, port connectivity, routing table, network interfaces, active connections, firewall status, process inspection, service status, MongoDB flow queries.
- IDS prediction from flow document is incorporated into diagnosis evidence.
- Trigger: administrator-initiated via `POST /api/diagnosis`.
- Results stored in `diagnosis_results` MongoDB collection.

**Paper claim:** The agent implements a structured multi-step diagnostic workflow, not open-ended LLM reasoning. Tool selection follows evidence-driven rules.

---

## 4. Missing or Unverifiable Capabilities

| Item | Status |
|------|--------|
| LLM-driven tool selection | NOT implemented (rule-based only) |
| Live-network IDS validation | Not available in current environment |
| Multi-agent collaboration | Not implemented |
| Automated remediation | Not implemented |

---

## 5. Recommended Benchmark Plan

1. **XGBoost IDS evaluation** — derive from v3 metadata (confusion matrix, precision/recall/F1)
2. **Feature importance analysis** — from `feature_importance_v2.csv`
3. **Feature extraction latency** — synthetic flow timing with `FeatureExtractor`
4. **Monitoring performance** — report historical baseline from old paper (cannot re-run without elevated privileges and live capture session)
5. **Agent diagnosis scenarios** — offline simulation with deterministic tool results
