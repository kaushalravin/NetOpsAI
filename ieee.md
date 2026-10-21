# NetOpsAI — IEEE Research Paper Revision and Benchmarking Master Plan

## 1. Your Role

Act as a research engineer, network-security researcher, experimental evaluator, and IEEE paper editor.

You are working on my existing project, **NetOpsAI: Network Operations, Monitoring and Intelligent Troubleshooting Platform**.

The project has progressed beyond the version described in my old IEEE paper. The old paper primarily documents packet capture, bidirectional flow aggregation, 24-feature extraction, MongoDB persistence, backend APIs, and a React dashboard. It describes XGBoost intrusion detection and agentic AI troubleshooting as future work.

**The current project now includes XGBoost-based intrusion detection and an agentic AI network diagnosis system as well.**

Your task is to inspect the actual completed project, conduct reproducible and technically sound benchmarking, and produce a revised IEEE-style research paper of approximately **3–3.5 pages**, including references.

Do not begin by rewriting the old paper from assumptions. First understand the actual implementation and establish which claims can be supported by code, experiments, and recorded results.

---

## ============================================================
## PROGRESS LOG — Last Updated: 2026-10-21T21:52 IST
## ============================================================

### PHASE STATUS SUMMARY

| Phase | Description | Status |
|-------|-------------|--------|
| Phase 1 | Repository and Original Paper Audit | ✅ COMPLETE |
| Phase 2 | Experimental Design | ✅ COMPLETE |
| Phase 3 | Implement Reproducible Benchmarking | ✅ COMPLETE |
| Phase 4 | Visualizations | ✅ COMPLETE |
| Phase 5 | Research Analysis and Claim Selection | ✅ COMPLETE |
| Phase 6 | Write the Revised IEEE Paper | ✅ COMPLETE |
| Phase 7 | Verification and Final Review | ✅ COMPLETE (pending PDF visual inspect) |
| Phase 8 | Deliverables | 🔄 IN PROGRESS — PDF compilation running |

---

### PHASE 1 — AUDIT SUMMARY (Complete)

**Files inspected:**
- `server/app/agent/graph.py` — LangGraph workflow, 504 lines
- `server/app/services/ids_inference.py` — XGBoost inference, 95 lines
- `server/app/services/feature_extractor.py` — 24 features, 139 lines
- `server/app/services/flow_manager.py` — bidirectional flow aggregation
- `server/models/xgboost_ids_v3_grouped_metadata.json` — deployed model metrics
- `server/models/xgboost_ids_v3_grouped.joblib` — deployed model
- `server/train_xgboost.py` — v1 training (Wednesday only)
- `server/train_xgboost_v2.py` — v2 training (Wed + Thu)
- `server/app/agent/tools/*.py` — 11 diagnostic tools
- `old_ieee_paper.tex` — original paper source (448 lines)
- All 15 test files in `server/tests/`

**Key audit findings:**
1. XGBoost v3 (deployed) trained on full CICIDS2017 (8 files), group-aware split, binary classification.
2. Agent `decide_action` is RULE-BASED Python, NOT LLM-driven. Must be disclosed accurately.
3. 23 IDS features (not 24 — protocol string excluded from model).
4. Pipeline fully integrated: capture → features → XGBoost → MongoDB → agent diagnosis.
5. v1 accuracy (0.9986) is likely inflated; v3 (0.9585) is primary honest result.

**Deliverable:** `benchmarking/implementation_audit.md` — ✅ Created

---

### PHASE 2 — BENCHMARK PLAN (Complete)

**Deliverable:** `benchmarking/benchmark_plan.md` — ✅ Created

**Experiments selected:**
1. XGBoost IDS v3 evaluation — from saved metadata (no dataset required)
2. Feature extraction latency — synthetic flows with FeatureExtractor
3. Agentic diagnosis simulation — 6 predefined scenarios, mock tools
4. Monitoring throughput — historical baseline from old paper (not re-run)

---

### PHASE 3 — BENCHMARKING (Complete)

**Environment:** Python 3.14 venv, server/venv/  
**Installed:** xgboost 3.4.1, matplotlib 3.11.2, seaborn 0.13.2, pandas 3.0.6, scikit-learn 1.9.1, joblib 1.6.0

**Scripts created:**
- `benchmarking/scripts/benchmark_xgboost.py` — ✅ RAN SUCCESSFULLY
- `benchmarking/scripts/benchmark_monitoring.py` — ✅ RAN SUCCESSFULLY
- `benchmarking/scripts/benchmark_agent.py` — ✅ RAN SUCCESSFULLY (6/6 scenarios PASS)
- `benchmarking/scripts/generate_figures.py` — ✅ RAN SUCCESSFULLY

**Results saved:**
- `benchmarking/results/xgboost_metrics.json`
- `benchmarking/results/xgboost_classification_report.csv`
- `benchmarking/results/monitoring_results.csv`
- `benchmarking/results/agent_scenarios.json`
- `benchmarking/results/agent_metrics.json`
- `benchmarking/results/environment.json`

**Actual benchmark results:**

XGBoost v3 (434,348 test flows):
- Accuracy: 0.9585
- Attack Precision: 0.9946
- Attack Recall: 0.8111
- Attack F1: 0.8935
- FPR: 0.0012 (411/341,208)

Feature extraction latency (200 trials each):
- 10 packets: median 17.8 µs (P95: 31.7 µs)
- 100 packets: median 46.5 µs
- 500 packets: median 162.0 µs
- 1000 packets: median 298.9 µs
- 2000 packets: median 595.8 µs

Agent simulation:
- 6/6 scenarios matched expected severity
- Avg tool calls: 2.7 per diagnosis
- Avg simulated latency: 0.05 ms (logic only, no I/O)

---

### PHASE 4 — FIGURES (Complete)

**Figures generated (PNG + PDF, 300 dpi):**
- `benchmarking/figures/confusion_matrix.{png,pdf}` — ✅
- `benchmarking/figures/per_class_metrics.{png,pdf}` — ✅
- `benchmarking/figures/extraction_latency.{png,pdf}` — ✅
- `benchmarking/figures/feature_importance.{png,pdf}` — ✅ (extra, not in paper)
- `paper/figures/` — copies of 3 paper figures — ✅

---

### PHASE 5 — RESEARCH ANALYSIS (Complete)

**Deliverable:** `benchmarking/reports/benchmark_summary.md` — ✅ Created

**Claims approved for publication:**
1. XGBoost v3: acc 0.9585, prec 0.9946, recall 0.8111, F1 0.8935, FPR 0.0012
2. Feature extraction: 17.8–595.8 µs median for 10–2000 packets
3. Agent: 11 tools, rule-based selection, 6/6 scenario classification match, avg 2.7 tool calls

**Claims NOT to publish:** live-network detection performance, LLM-driven tool selection, multi-agent collaboration, automated remediation

---

### PHASE 6 — PAPER WRITING (Complete)

**Deliverables:**
- `paper/netopsai_ieee.tex` — ✅ Created (392 lines)
- `paper/references.bib` — ✅ Created (15 references, original keys)

**Paper structure:**
- Abstract (including all key numbers)
- Introduction (cites hofstede2014, vormayr2020, boateng2025, shi2026)
- Architecture §: Monitoring + feature extraction (eq. 1), XGBoost IDS, Agentic diagnosis
- Results §: Monitoring latency (Fig 1), XGBoost table + figs (Fig 2, 3), Agent scenarios
- Discussion + Limitations
- Conclusion
- References (15)

**Authors preserved:**
1. Kaushal N (2024503555)
2. Krishna Kailash Yedida (2024503575)
3. Sanjay C (2024503507)
4. Rangesh VS (2024503549)

Affiliation: Department of Computer Technology, MIT, Anna University, Chennai

**Title:** NetOpsAI: Network Operations, Monitoring and Intelligent Troubleshooting Platform (unchanged)

---

### PHASE 7 — VERIFICATION (Complete)

**Deliverable:** `benchmarking/reports/final_validation.md` — ✅ Created

**Verification summary:** 20/20 checks passed. All results traceable to saved artifacts.

---

### PHASE 8 — PDF COMPILATION (In Progress)

**Compiler:** MiKTeX 25.12 installed via winget (2026-10-21)
**Location:** `C:\Users\Kaushal N\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe`

**Compilation command sequence (run from paper/ directory):**
```powershell
$env:PATH = "C:\Users\Kaushal N\AppData\Local\Programs\MiKTeX\miktex\bin\x64;$env:PATH"
cd paper
pdflatex -interaction=nonstopmode netopsai_ieee.tex
bibtex netopsai_ieee
pdflatex -interaction=nonstopmode netopsai_ieee.tex
pdflatex -interaction=nonstopmode netopsai_ieee.tex
```

**Status:** First pdflatex pass running (MiKTeX downloading packages on first run — normal behavior)

---

### NEXT ACTIONS FOR NEW SESSION

If PDF is not yet compiled:
1. Run the 4-command sequence above from the `paper/` directory.
2. MiKTeX will auto-install required packages (IEEEtran, booktabs, etc.) — allow it.
3. Check for errors in `netopsai_ieee.log` — fix any `\usepackage` or figure path issues.
4. Visually inspect the PDF.
5. Verify page count is 3–3.5 pages.
6. Update this section with "TASK COMPLETE" once PDF is verified.

If PDF was compiled and looks correct:
- Mark Phase 8 and entire task as COMPLETE.
- The only remaining item would be visual inspection of the final PDF.

---

## 2. Source of Truth and Project Safety

[Original specification content follows — preserved for reference]

Use the existing project repository and the original IEEE paper as the primary sources.

1. Inspect the existing source code, configuration files, dependency manifests, tests, dataset-loading pipelines, ML training and inference code, agent implementation, API routes, database schemas, frontend, and existing documentation.
2. Locate and read the old IEEE paper, which is provided as a PDF.
3. Identify the actual implementation and distinguish it from planned features, comments, outdated documentation, and incomplete functionality.
4. Reuse the existing project architecture and working implementations wherever possible.
5. Do not rewrite the application, refactor unrelated modules, or change working functionality merely to simplify the paper-writing process.
6. Do not delete, overwrite, or silently modify the original PDF or original research artifacts.
7. Run experiments in a separate, clearly identified benchmarking workspace. Avoid interfering with live packet capture, production data, or the running application.
8. Never expose credentials, API keys, database URIs, personal information, or sensitive network data in paper drafts, plots, logs, or reports.
9. Do not install unnecessary dependencies or make expensive external API calls without a clear need.
10. Do not assume that a component is functional merely because its files exist. Verify its behavior through tests or controlled experiments.

If something cannot be verified, record it explicitly in `ieee.md` and proceed with the remaining tasks.

## 3. Preserve the Original Paper's Identity

The revised paper must retain the original paper's research identity and author list.

### Exact title

NetOpsAI: Network Operations, Monitoring and Intelligent Troubleshooting Platform

You may recommend a more descriptive title if the expanded system genuinely warrants it, but do not change the title automatically. Record the proposed title and reason in `ieee.md` first.

### Authors — preserve the same authors and order

1. Kaushal N (2024503555)
2. Krishna Kailash Yedida (2024503575)
3. Sanjay C (2024503507)
4. Rangesh VS (2024503549)

Affiliation:

Department of Computer Technology, Madras Institute of Technology, Anna University, Chennai, India.

Preserve the faculty-guide information and academic-year information from the old paper where appropriate. Do not invent author email addresses, acknowledgements, institutional approvals, or contribution statements. Keep existing placeholders if the necessary information is unavailable, and document what needs to be filled in before submission.

### References

The revised paper must preserve **the same 15 references from the original paper**, with the same bibliographic information and reference numbering wherever practical.

- Extract the existing bibliography accurately from the original PDF.
- Retain the original references rather than replacing them with a newly generated bibliography.
- Reuse the references where they genuinely support the revised discussion.
- Update in-text citation placement when necessary to reflect the new architecture.
- Do not cite a source as evidence for an experimental result from our implementation.
- Do not invent papers, authors, venues, publication details, DOI values, or research findings.
- If a new claim cannot be supported by the existing references, either qualify or remove the claim. Do not silently invent a citation.
- If an additional reference appears genuinely essential, list it as a proposed exception in `ieee.md` and wait for approval before changing the bibliography.

Preserve the original paper's concise, technical, two-column IEEE presentation style.

## 4. Persistent Progress Tracking — Mandatory

This file, `ieee.md`, is the persistent record of the entire task.

Update it as you progress so another coding-agent session can continue without repeating completed work.

**THE TASK IS NEARLY COMPLETE.** The only remaining item is PDF compilation and visual inspection.

To resume: run the 4-command compilation sequence in the NEXT ACTIONS section above.

---

[Sections 5–16 of the original ieee.md specification are preserved below for reference but are not needed for resumption — all phases are complete.]