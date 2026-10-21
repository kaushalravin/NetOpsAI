# NetOpsAI — IEEE Research Paper Revision and Benchmarking Master Plan

## 1. Your Role

Act as a research engineer, network-security researcher, experimental evaluator, and IEEE paper editor.

You are working on my existing project, **NetOpsAI: Network Operations, Monitoring and Intelligent Troubleshooting Platform**.

The project has progressed beyond the version described in my old IEEE paper. The old paper primarily documents packet capture, bidirectional flow aggregation, 24-feature extraction, MongoDB persistence, backend APIs, and a React dashboard. It describes XGBoost intrusion detection and agentic AI troubleshooting as future work.

**The current project now includes XGBoost-based intrusion detection and an agentic AI network diagnosis system as well.**

Your task is to inspect the actual completed project, conduct reproducible and technically sound benchmarking, and produce a revised IEEE-style research paper of approximately **3–3.5 pages**, including references.

Do not begin by rewriting the old paper from assumptions. First understand the actual implementation and establish which claims can be supported by code, experiments, and recorded results.

## 2. Source of Truth and Project Safety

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

At the beginning of every session:

1. Read `ieee.md` completely.
2. Inspect the latest progress log and current artifacts.
3. Determine the last completed phase and any unresolved issues.
4. Resume from the first incomplete task instead of restarting the workflow.

After every significant task, update `ieee.md` with:

- Current phase and status.
- Files inspected or changed.
- Experiments run and exact commands used.
- Dataset identity, version, source, and sample counts where applicable.
- Hardware and software environment.
- Raw results and calculated metrics.
- Graphs and reports generated.
- Errors, limitations, and unresolved questions.
- The next concrete action.

Do not write only vague updates such as "benchmarking completed." Record the actual results and artifact paths.

Keep a dated progress history rather than deleting previous findings. Distinguish verified facts, hypotheses, failed experiments, and pending work.

If the available session or usage allowance is running low, prioritize updating `ieee.md`, saving experiment outputs, and documenting the exact next steps before doing further optional work.

**The latest progress recorded in `ieee.md` must always be sufficient for another Sonnet 4.6 session to continue the work.**

## 5. Phase 1 — Repository and Original Paper Audit

Do not write the new paper yet.

Inspect the complete project and produce an implementation inventory.

Identify and document:

### A. Network monitoring and flow aggregation

- Packet-capture mechanism and interface selection.
- Packet parsing and supported protocols.
- Bidirectional flow definition and termination behavior.
- Flow-level feature extraction.
- Exact number and definitions of extracted features.
- MongoDB storage and indexes.
- API endpoints and dashboard functionality.
- Current tests and their actual results.

### B. XGBoost intrusion detection

Determine exactly how the model is implemented.

Inspect:

- Dataset and dataset provenance.
- Labels and class definitions.
- Input feature selection and feature order.
- Preprocessing and missing-value handling.
- Training, validation, and test split.
- Model parameters and hyperparameters.
- Class imbalance treatment.
- Model artifact storage and loading.
- Prediction and alert-generation flow.
- Integration with the existing monitoring system.
- Whether predictions operate on live flows, stored flows, offline datasets, or a combination.
- Whether any baseline models or ablation experiments already exist.

Do not assume the model is trained correctly or that its reported accuracy is valid. Verify the evaluation methodology.

### C. Agentic AI network diagnosis

Determine exactly how the agent works.

Inspect:

- LLM provider and configured model, without exposing credentials.
- Agent framework and state/workflow definition.
- Tools exposed to the agent.
- How the agent obtains MongoDB flow records and network statistics.
- How it chooses diagnostic tools.
- Whether it can iteratively inspect tool results and select further tools.
- Whether it returns structured findings, evidence, severity, confidence, and recommendations.
- Whether diagnosis is triggered on demand by an administrator.
- Tool input validation, timeouts, iteration limits, and security restrictions.
- How agent results are persisted and displayed.
- Existing tests and available execution logs.

Distinguish a genuinely iterative, tool-using agent from a fixed sequence of diagnostic functions.

Do not claim autonomous reasoning, multi-agent collaboration, automated remediation, or real-time operation unless the actual implementation demonstrates it.

### D. System integration

Determine whether the implemented pipeline is:

Packet capture → flow aggregation → feature extraction → MongoDB → XGBoost inference/alerting → administrator-triggered agentic diagnosis → structured findings and recommendations.

Adapt this sequence to match the actual code. If any stage differs or is only partially implemented, document the difference.

### Phase 1 deliverable

Create `benchmarking/implementation_audit.md` containing:

- Verified architecture.
- Component-to-file mapping.
- Actual implemented capabilities.
- Current test status.
- Candidate performance measurements.
- Missing or unverifiable capabilities.
- Potential experimental risks.
- A recommended benchmark plan.

Update `ieee.md` with a concise audit summary.

Do not invent missing implementation details.

## 6. Phase 2 — Experimental Design

Before executing benchmarks, define the experimental protocol in `benchmarking/benchmark_plan.md`.

Choose experiments that directly evaluate the actual system and fit within a small IEEE paper.

Prioritize three dimensions:

1. Network monitoring and feature-extraction performance.
2. XGBoost intrusion-detection performance.
3. Agentic diagnosis effectiveness, latency, and tool-use behavior.

Avoid conducting experiments merely to produce more graphs. Each experiment must answer a research question.

### A. Monitoring and feature extraction

Where feasible, measure:

- Packets captured per second.
- Flows generated per second.
- Packet and flow counts over time.
- Feature-extraction latency per flow.
- Extraction latency against flow size.
- Memory usage during sustained capture.
- CPU utilization during capture.
- API responsiveness during monitoring.
- Database persistence performance, if it can be measured reliably.

Compare against the old paper's baseline only when the setup is sufficiently comparable.

The previous paper reports approximately 90,564 captured packets and 14,935 persisted flows during 32.2 seconds, approximately 2.8 × 10³ packets/s, and feature-extraction times of 9.4–355 microseconds for flows containing 10–2,000 packets.

Treat these as **historical baseline measurements**, not new experimental results. Reproduce them only if the environment and methodology permit a meaningful comparison. Clearly explain any differences in hardware, traffic, configuration, or measurement method.

Use repeated trials when practical. Report sample counts and appropriate statistics such as median, mean, standard deviation, percentiles, or confidence intervals.

### B. XGBoost intrusion-detection evaluation

Evaluate the model using a valid, reproducible protocol.

First establish:

- Dataset source and version.
- Number of samples and features.
- Class distribution.
- Training, validation, and test sample counts.
- Exact feature set.
- Whether the split is random, stratified, temporal, or grouped.
- Whether repeated flows, duplicate records, or correlated samples could leak across splits.

Avoid data leakage. Fit preprocessing only on the training partition. Use a held-out test set that was not used for model selection or threshold tuning. Where appropriate, use stratification, grouping, or temporal separation to avoid an unrealistically easy evaluation.

Report the metrics supported by the task, such as:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- Macro-F1 and weighted-F1 for multiclass or imbalanced data.
- Confusion matrix.
- Per-class performance.
- ROC-AUC or PR-AUC only when appropriate for the task and label structure.
- Inference latency and throughput, if measured reliably.

If class imbalance is substantial, do not use accuracy as the sole performance measure.

For binary classification, report class-specific results and explain the positive class. For multiclass classification, clearly state the averaging method.

Where meaningful and computationally feasible, compare XGBoost against a simple, reproducible baseline, such as a majority-class predictor or an appropriate conventional classifier. Use the same held-out evaluation protocol.

Do not compare models using inconsistent test sets or preprocessing.

If the dataset is public or curated rather than captured from a live network, explicitly state that limitation. Do not describe benchmark-dataset accuracy as proof of live-network detection effectiveness.

If the existing training code has leakage or evaluation defects, document them. Fixing them must not silently change the deployed model. Record the original result, corrected protocol, and resulting metrics separately.

### C. Agentic AI evaluation

Design a small, controlled evaluation that measures what the implemented agent can actually do.

Use representative, reproducible diagnostic scenarios, selected according to the tools and capabilities found during the audit. Examples may include:

- A healthy or normal flow.
- A suspected high-latency connection.
- A failed DNS resolution.
- An unreachable destination.
- A port-connectivity failure.
- Insufficient evidence to reach a reliable conclusion.

Do not assume all these scenarios can be tested in the current environment. Use only feasible, safe, and relevant scenarios.

Measure appropriate metrics such as:

- Scenario-level diagnosis correctness, using predefined expected outcomes.
- Evidence consistency with observed tool results.
- Tool-selection appropriateness.
- Successful task-completion rate.
- Number of tool calls per diagnosis.
- Diagnosis latency.
- Failure and timeout rates.
- Whether uncertainty is communicated when evidence is insufficient.

Define the evaluation criteria before interpreting the results.

Use a fixed test set of scenarios and record the input, expected outcome, actual outcome, tools called, tool outputs, elapsed time, and evaluation decision.

Where correctness is subjective, define a transparent rubric and acknowledge the limitations. Do not claim statistical generality from a handful of demonstrations.

Do not present the LLM's self-reported confidence as calibrated probability or as an independently verified correctness score.

Do not evaluate the agent solely by showing one successful demo. Include failures, incomplete diagnoses, or limitations when observed.

Keep agent testing isolated from sensitive networks. Do not allow unrestricted terminal execution or uncontrolled changes to system configuration.

### D. Benchmark integrity

Never fabricate, estimate, or manually adjust experimental results to improve the paper.

Do not:

- Invent test samples or measurement values.
- Report expected values as observed values.
- Hide failed trials without explanation.
- Claim statistical significance without a suitable test.
- Report training-set performance as test performance.
- Claim zero false positives unless verified.
- Claim real-world generalization without supporting evidence.
- Treat a successful API response as proof that the diagnosis is correct.

If a benchmark cannot be completed, report it as unavailable or incomplete and use a narrower claim supported by the evidence.

## 7. Phase 3 — Implement Reproducible Benchmarking

Create a dedicated `benchmarking/` directory without disturbing the existing application.

A suggested structure is:

benchmarking/
- implementation_audit.md
- benchmark_plan.md
- README.md
- requirements.txt
- scripts/
  - benchmark_monitoring.py
  - benchmark_xgboost.py
  - benchmark_agent.py
  - generate_figures.py
- results/
  - monitoring_results.csv
  - xgboost_metrics.json
  - xgboost_classification_report.csv
  - agent_scenarios.json
  - agent_metrics.json
  - environment.json
- figures/
- reports/

Adapt the structure to the actual implementation. Do not create empty or misleading artifacts merely to match this example.

Use Python for benchmarking. Use **Matplotlib and Seaborn** for publication-quality graphs.

Prioritize the reliability of experiments over the number of scripts. Scripts are desirable and should be included where feasible, but they are lower priority than valid measurements and the paper itself.

Every script must:

1. Document its purpose and prerequisites.
2. Use the existing model and feature pipeline where appropriate.
3. Accept configurable input paths and parameters.
4. Use fixed random seeds wherever randomness is involved.
5. Save machine-readable results, not just terminal output.
6. Record errors and failed trials.
7. Avoid overwriting source datasets or trained models.
8. Include clear execution instructions.
9. Make it possible to reproduce the reported figures from saved results.

Do not train a different model just to make benchmarking easier if the goal is to evaluate the existing deployed model. If retraining is necessary for a valid experiment, distinguish the newly evaluated model from the deployed artifact.

For live monitoring benchmarks, ensure capture and aggregation are not accidentally duplicated. Isolate experiments from production data and avoid generating uncontrolled traffic.

If a benchmark depends on a running MongoDB instance, a particular network interface, API key, LLM service, or external dataset, document that dependency explicitly.

## 8. Phase 4 — Visualizations

Use Matplotlib and Seaborn to generate a small number of meaningful, IEEE-ready figures.

Possible figures, subject to actual results:

1. **XGBoost confusion matrix** — include readable class labels.
2. **Per-class precision, recall, and F1-score** — especially useful for imbalanced intrusion classes.
3. **Monitoring or feature-extraction performance** — throughput or latency against traffic volume or flow size.
4. **Agentic diagnosis evaluation** — scenario-level success, latency, or tool-call count.

Choose only figures that add real value to the paper. Prefer approximately two to four strong figures, subject to the page limit.

Requirements:

- Use consistent typography and units.
- Label axes clearly.
- Include legends only when necessary.
- Use legible labels in the final two-column print layout.
- Avoid decorative graphics, gradients, excessive colors, 3D plots, unnecessary icons, and dashboard-style visuals.
- Avoid plotting fabricated data or smoothing away meaningful variation.
- Use appropriate logarithmic axes only when justified.
- Save figures as high-resolution PNG and preferably vector PDF.
- Ensure figure text remains readable at IEEE column width.
- Provide figure captions that explain what was measured, under which conditions, and what the plot demonstrates.
- Keep figure numbering consistent with the paper.

Do not force every generated figure into the paper. Keep additional plots in the benchmarking folder when they are useful for analysis but do not fit the page limit.

## 9. Phase 5 — Research Analysis and Claim Selection

After benchmarking, summarize the evidence before drafting the paper.

Create `benchmarking/reports/benchmark_summary.md` containing:

- Experimental setup.
- Dataset and environment.
- Important numerical results.
- Comparison with the old paper, where valid.
- Strengths and weaknesses of the current system.
- Threats to validity.
- Results that are suitable for publication.
- Results that must not be claimed.
- The most important technical contribution supported by the evidence.

The paper should answer:

1. What problem does NetOpsAI address?
2. How does the unified monitoring and flow-processing pipeline work?
3. How is XGBoost integrated, and how well does it perform under the stated evaluation?
4. What role does the agentic AI system play in diagnosis?
5. How was the system benchmarked, and what do the results establish?
6. What are the limitations of the current evaluation?

Do not present the project as more mature or autonomous than it is.

Clearly separate:
- Implementation facts.
- Experimental observations.
- Interpretation of those observations.
- Future work.

## 10. Phase 6 — Write the Revised IEEE Paper

Only begin drafting after the implementation audit and primary benchmarks are complete, or after documenting why particular experiments could not be completed.

Target **3–3.5 IEEE pages including references**, preferably using the original paper's two-column layout.

Use a concise, technical, research-paper style.

Avoid AI-generated filler, generic claims, unnecessary adjectives, repetitive summaries, inflated contributions, and promotional language.

### Recommended organization

**Title and authors**

Retain the title and exact author list unless a change has been approved.

**Abstract**

A single compact paragraph that describes:

- The network monitoring problem.
- The unified system.
- Flow-level feature extraction.
- XGBoost intrusion detection.
- Agentic AI troubleshooting.
- The most important measured results.
- The primary conclusion.

Every numerical claim must be traceable to saved experimental results.

**Index Terms**

Use a short, relevant list, such as network monitoring, flow-based intrusion detection, XGBoost, agentic AI, network troubleshooting, and network security.

**I. Introduction**

Explain the problem, motivation, limitations of fragmented monitoring and detection workflows, and the paper's contributions. Cite the original references where appropriate.

**II. System Architecture and Methodology**

Describe the actual architecture, including:

- Packet capture and flow aggregation.
- The 24-feature representation, if confirmed by the current implementation.
- MongoDB and API integration.
- XGBoost training and inference pipeline.
- Agentic diagnosis workflow and its controlled tools.
- How alerts, diagnosis requests, and outputs connect.

Use one compact architecture diagram if it provides more value than additional prose.

**III. Experimental Setup and Results**

Summarize the reproducible experimental methodology and the most important results.

Include relevant metrics for monitoring performance, XGBoost, and agentic diagnosis. Use a concise table and/or one or two high-value figures when possible.

Explain the dataset, evaluation split, and important measurement conditions. Avoid excessive implementation details that do not support the research contribution.

**IV. Discussion and Limitations**

Discuss the meaning of the results, limitations, and any gap between offline detection performance and real-world network behavior.

Explicitly state relevant limitations of the dataset, test environment, agent evaluation size, external LLM dependence, or lack of live-network validation when applicable.

**V. Conclusion**

Summarize what was implemented and what the experiments demonstrate. Mention only the most relevant next steps.

**References**

Preserve the same 15 references from the original paper.

### Page-budget guidance

Treat the page count as a hard constraint, not a reason to remove important experimental qualifications.

Aim for approximately:

- Abstract, index terms, and introduction: 0.5–0.7 pages.
- Architecture and methodology: 0.8–1.0 pages.
- Experimental setup and results: 0.8–1.0 pages.
- Discussion and conclusion: 0.3–0.4 pages.
- References and remaining layout: whatever space is required to keep the total within approximately 3–3.5 pages.

Adjust based on the actual IEEE template and reference density.

Do not shrink the font below the template's normal requirements, remove necessary citations, or make figures unreadable simply to meet the page limit.

## 11. IEEE Formatting and Technical Quality

Prefer the existing paper's source format if it can be recovered reliably. Otherwise, create a LaTeX paper using an appropriate IEEE conference template.

Suggested final artifacts:

- `paper/netopsai_ieee.tex`
- `paper/netopsai_ieee.pdf`
- `paper/figures/`
- `paper/README.md`

Preserve the old PDF.

Requirements:

- Proper IEEE two-column formatting.
- Correct title, author names, and affiliation.
- Numbered section headings.
- Correctly numbered equations, tables, figures, and citations.
- Consistent notation and units.
- Correct placement and readability of figures.
- No missing references or broken citations.
- No placeholder text accidentally presented as finalized content.
- No overfull equations or unreadable tables.
- No unexplained abbreviations.
- No unsupported claims of novelty or superiority.

If the local environment cannot compile the paper, save the complete LaTeX source and report the exact compilation limitation. Do not claim a PDF was generated unless it exists and has been inspected.

## 12. Plagiarism and Research Integrity

The revised paper must be original in wording and scientifically honest.

- Write the narrative independently, using the old paper as a source of project facts, author identity, technical continuity, and references.
- Do not copy passages from unrelated papers, online articles, or existing abstracts.
- Properly cite the work of others.
- Reuse project-specific facts and mathematical definitions when appropriate, but rewrite the surrounding explanation in a clear and original way.
- Do not paraphrase another paper sentence by sentence.
- Do not invent citations or claim that an existing reference supports something it does not.
- Do not copy an existing paper's experimental results.
- Do not describe a similarity-check score as proof of zero plagiarism.
- Do not claim that AI detection or plagiarism detection is guaranteed.
- Keep claims of novelty proportionate to what the project actually contributes.

The final paper must read like a concise engineering research paper written by the project authors, not a generic AI-generated summary.

## 13. Phase 7 — Verification and Final Review

Before declaring the task complete:

1. Re-run the relevant existing tests where feasible.
2. Verify that the benchmarking scripts execute using documented commands.
3. Recalculate reported metrics from saved machine-readable results.
4. Confirm that every paper result matches its underlying artifact.
5. Check the confusion matrix against the classification report.
6. Check all graph labels, units, legends, and captions.
7. Verify that all 15 original references are retained and citations are valid.
8. Verify the author names, IDs, order, and affiliation.
9. Check the final paper's page count.
10. Inspect the rendered PDF visually, including both columns, tables, equations, figures, and the reference section.
11. Confirm that no unsupported claims, invented results, stale future-work statements, or accidental placeholders remain.
12. Record the final status and remaining limitations in `ieee.md`.

Create `benchmarking/reports/final_validation.md` containing a concise checklist of completed checks, their results, and any unresolved limitations.

Do not report successful validation for checks that were not actually performed.

## 14. Phase 8 — Deliverables

Prioritize the deliverables in this order:

**Priority 1 — Required**

- Revised IEEE paper PDF, approximately 3–3.5 pages.
- Complete editable LaTeX source.
- Same authors and original 15 references.
- Verified benchmark results and a clear description of the evaluation methodology.
- Publication-ready figures and tables.
- Updated `ieee.md` with the full progress record and continuation instructions.

**Priority 2 — Strongly preferred**

- Benchmarking plan and implementation audit.
- Machine-readable results in CSV/JSON.
- Final benchmark summary.
- Reproducible figure-generation script using Matplotlib and Seaborn.
- Instructions for reproducing the experiments.

**Priority 3 — Optional**

- Additional benchmarking scripts.
- Extra plots that do not fit the paper.
- Additional performance analyses that are valid but unnecessary for the final manuscript.

If time or compute is limited, finish the required paper and preserve a clear record of any incomplete experiments rather than spending excessive time on optional scripts.

## 15. Working Protocol for Antigravity

Work incrementally. Do not attempt to complete every phase in one unverified pass.

At the beginning of each phase:

1. Read the relevant parts of `ieee.md`.
2. Identify the required inputs and dependencies.
3. State the intended changes and expected outputs.
4. Perform the work.
5. Verify the result.
6. Update `ieee.md`.
7. Record the next phase and any outstanding blockers.

Do not ask me to manually summarize files that you can inspect directly. If a genuinely essential piece of information is unavailable, record the gap and ask a concise question rather than inventing an answer.

Avoid unnecessary refactoring, excessive token consumption, redundant analysis, and repeated work.

Keep all benchmark outputs and paper artifacts inside the project workspace. Do not commit credentials or sensitive datasets.

### Initial execution instruction

**Start with Phase 1 only.**

Inspect the original IEEE paper and the existing project repository. Create or update the implementation audit, benchmark plan outline, and persistent progress log.

Do not draft the final paper or report new benchmark values yet.

At the end of Phase 1, summarize the verified implementation, the files inspected, the benchmark experiments proposed, the major risks, and the exact next step. Update `ieee.md` before stopping.

Then proceed through the remaining phases incrementally, updating `ieee.md` after every significant milestone. If a session ends or I switch accounts, the next session must be able to resume from this file without repeating completed work.

## 16. Mandatory Final Deliverable — Completed IEEE Paper

**The task is NOT complete until the final revised IEEE research paper has been generated and saved.**

After completing the implementation audit, benchmarking, results analysis, and manuscript writing, you MUST deliver:

1. `paper/netopsai_ieee.pdf` — the final, compiled, visually inspected IEEE paper, targeting 3–3.5 pages.
2. `paper/netopsai_ieee.tex` — the complete editable LaTeX source used to generate the PDF.
3. `paper/figures/` — the figures used in the paper.
4. `benchmarking/` — reproducible benchmark scripts and results where feasible.
5. The updated root `ieee.md` — progress history, benchmark findings, completion status, and instructions for continuing if anything remains unfinished.

The final paper must describe the verified, completed NetOpsAI system, including network monitoring, flow aggregation, feature extraction, XGBoost intrusion detection, and agentic AI network troubleshooting, to the extent supported by the implementation and experiments.

Preserve the original four authors in their original order, their affiliation, and the original 15 references. Retain the original IEEE two-column style, while ensuring that the revised content and experimental results are accurate.

Before delivery:
- Compile the LaTeX source into a PDF.
- Inspect the rendered PDF for formatting problems.
- Verify the final page count.
- Check that every reported result matches the saved benchmark outputs.
- Check the references, citations, author details, tables, and figure captions.
- Remove outdated statements that describe implemented components as future work.
- Clearly disclose experiments that could not be completed and limitations that affect the conclusions.

**Do not stop after producing an audit, a benchmark plan, graphs, or a manuscript draft.** Continue through all remaining phases until the final PDF and editable source are produced.

If a genuine environment limitation prevents PDF compilation, save the complete LaTeX source, document the exact blocker, and provide the precise command needed to compile it. Never claim that a PDF exists unless it has actually been generated.

Update `ieee.md` after each phase and mark the task COMPLETE only after checking the final deliverables. If credits or session time run out, save all progress and clearly identify the next unfinished task so a new session can finish the paper.