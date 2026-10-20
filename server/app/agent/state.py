"""
Diagnosis Agent State — structured state passed between LangGraph nodes.
"""
from typing import Any, Dict, List, Optional, TypedDict


class DiagnosisState(TypedDict, total=False):
    diagnosis_id: str
    user_query: Optional[str]
    flow_id: Optional[str]

    # Network context loaded from MongoDB
    network_context: Optional[Dict[str, Any]]
    relevant_flows: List[Dict[str, Any]]
    relevant_statistics: Optional[Dict[str, Any]]

    # Tool decision & execution
    next_action: Optional[str]
    tool_to_call: Optional[str]
    tool_args: Optional[Dict[str, Any]]

    # Tool tracking
    tools_available: List[str]
    tools_used: List[str]
    tool_results: List[Dict[str, Any]]

    # Findings and diagnosis
    findings: List[str]
    evidence: List[str]
    diagnosis: Optional[str]
    summary: Optional[str]
    severity: str           # LOW | MEDIUM | HIGH | CRITICAL | UNKNOWN
    confidence: float
    recommendations: List[str]

    # Execution tracking
    iteration_count: int
    execution_steps: List[Dict[str, Any]]
    status: str             # PENDING | RUNNING | COMPLETED | FAILED
    error: Optional[str]
