"""
LangGraph workflow for NetOpsAI Agentic AI Network Diagnosis.
Implements multi-step reasoning, tool selection, evidence collection,
maximum iteration enforcement, and structured diagnosis generation.
"""
import logging
import time
from typing import Any, Dict, List, Optional

from langgraph.graph import StateGraph, START, END

from app.core.config import settings
from app.agent.state import DiagnosisState
from app.agent.tool_registry import get_tool, diagnostic_tools, tool_map
from app.agent.prompts import SYSTEM_PROMPT
from app.database.repositories.flow_repository import flow_repository

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Node 1: Load Diagnosis Context
# ---------------------------------------------------------------------------
def load_context_node(state: DiagnosisState) -> Dict[str, Any]:
    """Retrieve flow data from MongoDB (if flow_id is present) and current network stats."""
    flow_id = state.get("flow_id")
    flow_doc = None
    execution_steps = list(state.get("execution_steps", []))

    if flow_id:
        try:
            flow_doc = flow_repository.get_by_id(flow_id)
        except Exception as e:
            logger.error(f"Error loading flow {flow_id}: {e}")

    # Also load general network statistics for background context
    stats = {}
    try:
        stats = flow_repository.get_current_stats()
    except Exception as e:
        logger.warning(f"Could not load network stats: {e}")

    execution_steps.append({
        "step": len(execution_steps) + 1,
        "action": f"Retrieved network context from MongoDB" if flow_id else "Retrieved general network statistics",
        "source": "MongoDB"
    })

    return {
        "network_context": flow_doc,
        "relevant_statistics": stats,
        "tools_available": [t.name for t in diagnostic_tools],
        "tools_used": list(state.get("tools_used", [])),
        "tool_results": list(state.get("tool_results", [])),
        "findings": list(state.get("findings", [])),
        "evidence": list(state.get("evidence", [])),
        "execution_steps": execution_steps,
        "iteration_count": 0,
        "status": "RUNNING"
    }


# ---------------------------------------------------------------------------
# Node 2: Analyze Situation & Select Next Action
# ---------------------------------------------------------------------------
def decide_action_node(state: DiagnosisState) -> Dict[str, Any]:
    """
    Decide whether another diagnostic tool is needed, and if so, which tool and args.
    Can use configured LLM (OpenAI/Ollama) or rule-based evidence-driven logic.
    """
    iteration = state.get("iteration_count", 0)
    max_steps = settings.MAX_DIAGNOSIS_STEPS
    tools_used = state.get("tools_used", [])
    network_ctx = state.get("network_context") or {}
    query = state.get("user_query") or ""
    tool_results = state.get("tool_results", [])

    # Stop condition: reached max steps
    if iteration >= max_steps:
        return {"next_action": "finalize"}

    # Extract target host / port from context or query
    dest_ip = network_ctx.get("destination_ip")
    dest_port = network_ctx.get("destination_port")
    protocol = network_ctx.get("protocol", "TCP")

    # If query mentions a domain or IP, try to use it if dest_ip is missing
    if not dest_ip and query:
        # Check if query contains an IP or domain-like string
        words = [w.strip("?,.:;'\"") for w in query.split()]
        for w in words:
            if "." in w and len(w) > 3 and not w.endswith("."):
                dest_ip = w
                break

    # If still no destination IP and no query specific target, inspect local network
    if not dest_ip:
        if "inspect_network_interfaces" not in tools_used:
            return {
                "next_action": "call_tool",
                "tool_to_call": "inspect_network_interfaces",
                "tool_args": {}
            }
        elif "inspect_routing_table" not in tools_used:
            return {
                "next_action": "call_tool",
                "tool_to_call": "inspect_routing_table",
                "tool_args": {}
            }
        else:
            return {"next_action": "finalize"}

    # Destination exists: Step-by-step diagnostic workflow
    # 1. First test basic ping reachability
    if "ping_host" not in tools_used:
        # Check if target is a hostname or IP
        return {
            "next_action": "call_tool",
            "tool_to_call": "ping_host",
            "tool_args": {"host": dest_ip, "count": 4, "timeout": settings.PING_TIMEOUT_SECONDS}
        }

    # Evaluate ping results
    ping_result = next((r.get("result") for r in tool_results if r.get("tool") == "ping_host"), None)
    has_packet_loss = False
    high_latency = False
    ping_failed = False

    if ping_result:
        if not ping_result.get("success", False):
            ping_failed = True
        else:
            loss = ping_result.get("packet_loss_percent", 0.0)
            avg_lat = ping_result.get("avg_latency_ms", 0.0)
            if loss > 0:
                has_packet_loss = True
            if avg_lat > 100.0:
                high_latency = True

    # 2. If ping failed, high latency, or packet loss detected -> run traceroute to identify hop
    if (ping_failed or has_packet_loss or high_latency) and "traceroute_host" not in tools_used:
        return {
            "next_action": "call_tool",
            "tool_to_call": "traceroute_host",
            "tool_args": {"host": dest_ip, "max_hops": 10, "timeout": 2}
        }

    # 3. If port is present, check port connectivity
    if dest_port and "check_port_connectivity" not in tools_used:
        try:
            port_num = int(dest_port)
            return {
                "next_action": "call_tool",
                "tool_to_call": "check_port_connectivity",
                "tool_args": {"host": dest_ip, "port": port_num, "timeout": settings.PORT_TIMEOUT_SECONDS}
            }
        except (ValueError, TypeError):
            pass

    # 4. If query involves DNS or domain name
    if ("dns" in query.lower() or not dest_ip.replace(".", "").isdigit()) and "dns_lookup" not in tools_used:
        return {
            "next_action": "call_tool",
            "tool_to_call": "dns_lookup",
            "tool_args": {"hostname": dest_ip}
        }

    # 5. Check active connections or routes if needed
    if "inspect_routing_table" not in tools_used and (ping_failed or has_packet_loss):
        return {
            "next_action": "call_tool",
            "tool_to_call": "inspect_routing_table",
            "tool_args": {}
        }

    # Enough evidence collected
    return {"next_action": "finalize"}


# ---------------------------------------------------------------------------
# Node 3: Execute Selected Tool
# ---------------------------------------------------------------------------
def execute_tool_node(state: DiagnosisState) -> Dict[str, Any]:
    """Execute the chosen tool in a controlled sandbox with timeout and structured outputs."""
    tool_name = state.get("tool_to_call")
    tool_args = state.get("tool_args", {})
    tools_used = list(state.get("tools_used", []))
    tool_results = list(state.get("tool_results", []))
    findings = list(state.get("findings", []))
    evidence = list(state.get("evidence", []))
    execution_steps = list(state.get("execution_steps", []))
    iteration = state.get("iteration_count", 0) + 1

    if not tool_name:
        return {"iteration_count": iteration}

    tools_used.append(tool_name)
    target_str = str(tool_args.get("host") or tool_args.get("hostname") or tool_args.get("port") or "local system")

    execution_steps.append({
        "step": len(execution_steps) + 1,
        "action": f"Executed {tool_name}",
        "target": target_str
    })

    # Execute tool
    try:
        t = get_tool(tool_name)
        res = t.invoke(tool_args)
    except Exception as e:
        logger.error(f"Error executing tool {tool_name}: {e}")
        res = {"success": False, "error": str(e)}

    tool_results.append({
        "tool": tool_name,
        "input": tool_args,
        "result": res
    })

    # Derive finding and evidence items based on tool output
    if tool_name == "ping_host":
        if res.get("success"):
            loss = res.get("packet_loss_percent", 0.0)
            avg_lat = res.get("avg_latency_ms", 0.0)
            evidence.append(f"ICMP ping to {res.get('host')} reported {loss}% packet loss and {avg_lat} ms average round-trip latency.")
            if loss > 0 or avg_lat > 100:
                findings.append(f"Degraded connectivity to {res.get('host')}: {loss}% loss, {avg_lat} ms latency.")
            else:
                findings.append(f"Host {res.get('host')} is directly reachable with normal latency ({avg_lat} ms).")
        else:
            evidence.append(f"ICMP ping to {tool_args.get('host')} failed: {res.get('error', 'Unreachable')}")
            findings.append(f"Destination {tool_args.get('host')} is not responding to ICMP ping.")

    elif tool_name == "traceroute_host":
        if res.get("success"):
            hops_count = res.get("hops_completed", len(res.get("hops", [])))
            evidence.append(f"Traceroute reached {hops_count} hops toward {res.get('host')}.")
            findings.append(f"Network path inspection completed ({hops_count} hops).")
        else:
            evidence.append(f"Traceroute inspection: {res.get('error', 'Hop tracing limited or blocked')}")

    elif tool_name == "check_port_connectivity":
        if res.get("reachable"):
            lat = res.get("latency_ms", 0.0)
            evidence.append(f"Port {res.get('port')} on {res.get('host')} is open and reachable (connect time: {lat} ms).")
            findings.append(f"Service port {res.get('port')} is responding.")
        else:
            evidence.append(f"Port {tool_args.get('port')} on {tool_args.get('host')} connection refused or timed out.")
            findings.append(f"Port {tool_args.get('port')} is unreachable or closed.")

    elif tool_name == "dns_lookup":
        if res.get("resolved"):
            addrs = ", ".join(res.get("addresses", []))
            evidence.append(f"DNS lookup for {res.get('hostname')} resolved to: {addrs}")
            findings.append(f"DNS resolution functional for {res.get('hostname')}.")
        else:
            evidence.append(f"DNS lookup for {tool_args.get('hostname')} failed: {res.get('error')}")
            findings.append(f"DNS failure resolving {tool_args.get('hostname')}.")

    elif tool_name == "inspect_routing_table":
        routes = res.get("routes", [])
        evidence.append(f"Local routing table contains {len(routes)} active routes.")

    elif tool_name == "inspect_network_interfaces":
        ifaces = res.get("interfaces", [])
        evidence.append(f"Inspected {len(ifaces)} network interfaces on the host.")

    elif tool_name in ("inspect_connections", "check_firewall_status", "inspect_process", "inspect_service_status"):
        success = res.get("success", True)
        evidence.append(f"Tool '{tool_name}' executed (success={success}). Results recorded.")

    else:
        # Generic fallback for any other registered tool
        evidence.append(f"Tool '{tool_name}' was executed. Result recorded for analysis.")

    return {
        "tools_used": tools_used,
        "tool_results": tool_results,
        "findings": findings,
        "evidence": evidence,
        "execution_steps": execution_steps,
        "iteration_count": iteration,
    }


# ---------------------------------------------------------------------------
# Node 4: Synthesize Final Diagnosis
# ---------------------------------------------------------------------------
def finalize_diagnosis_node(state: DiagnosisState) -> Dict[str, Any]:
    """
    Synthesize all collected evidence and findings into a structured diagnosis report.
    Adheres strictly to SEVERITY: LOW | MEDIUM | HIGH | CRITICAL | UNKNOWN.
    Distinguishes OBSERVATION from INFERENCE from DIAGNOSIS.
    """
    evidence = list(state.get("evidence", []))
    findings = list(state.get("findings", []))
    tools_used = state.get("tools_used", [])
    network_ctx = state.get("network_context") or {}
    tool_results = state.get("tool_results", [])
    query = state.get("user_query")

    # Add flow observations into evidence if available
   
    # Add flow observations and persisted IDS evidence.
    ids_prediction = str(
        network_ctx.get("ids_prediction", "UNAVAILABLE")
    ).upper()
    ids_probability = network_ctx.get("ids_attack_probability")
    ids_threshold = network_ctx.get("ids_threshold", 0.25)
    ids_model_version = network_ctx.get("ids_model_version", "unknown")

    if ids_prediction not in {"ATTACK", "BENIGN", "UNAVAILABLE"}:
        ids_prediction = "UNAVAILABLE"

    if network_ctx:
        duration = network_ctx.get("flow_duration", 0)
        total_packets = (
            (network_ctx.get("total_forward_packets") or 0)
            + (network_ctx.get("total_backward_packets") or 0)
        )
        bytes_sec = network_ctx.get("flow_bytes_per_second", 0)
        iat_mean = network_ctx.get("flow_iat_mean", 0)
        protocol = network_ctx.get("protocol", "Unknown")
        source_ip = network_ctx.get("source_ip", "")
        destination_ip = network_ctx.get("destination_ip", "")

        evidence.insert(
            0,
            f"Observed {protocol} flow {source_ip} -> {destination_ip}: "
            f"{total_packets} packets, duration {duration}s, "
            f"{bytes_sec} B/s, mean IAT {iat_mean}s."
        )

        if ids_prediction == "UNAVAILABLE":
            evidence.insert(
                0,
                "ML IDS observation: no usable flow verdict is available. "
                f"Model version recorded: {ids_model_version}."
            )
        else:
            probability_text = (
                f"{ids_probability:.4f}"
                if isinstance(ids_probability, (int, float))
                else "unavailable"
            )
            evidence.insert(
                0,
                f"ML IDS observation: {ids_prediction}; "
                f"estimated attack probability={probability_text}; "
                f"threshold={ids_threshold}; model={ids_model_version}. "
                "This is a model prediction, not confirmation of an attack."
            )

    # Determine severity and summary based on evidence
    ping_res = next((r.get("result") for r in tool_results if r.get("tool") == "ping_host"), None)
    port_res = next((r.get("result") for r in tool_results if r.get("tool") == "check_port_connectivity"), None)
    dns_res = next((r.get("result") for r in tool_results if r.get("tool") == "dns_lookup"), None)

    recommendations: List[str] = []
    severity = "LOW"
    confidence = 0.85
    summary = "Network connectivity and diagnostic tests completed normally."

    # Analyze critical conditions
    if ping_res and not ping_res.get("success", False) and port_res and not port_res.get("reachable", False):
        severity = "HIGH"
        confidence = 0.90
        summary = f"Destination {ping_res.get('host')} is completely unreachable (ICMP ping and TCP port connection failed)."
        recommendations.append("Check physical and gateway connectivity to the target host.")
        recommendations.append("Verify destination host power status and firewall ingress rules.")
        recommendations.append("Inspect intermediate router forwarding tables.")

    elif ping_res and not ping_res.get("success", False):
        if port_res and port_res.get("reachable"):
            severity = "MEDIUM"
            confidence = 0.85
            summary = f"Destination {ping_res.get('host')} blocked ICMP echo requests, but TCP port {port_res.get('port')} is open and responding."
            recommendations.append("ICMP echo requests appear filtered by an upstream firewall. Confirm ICMP policy.")
        else:
            severity = "HIGH"
            confidence = 0.80
            summary = f"Destination {ping_res.get('host')} did not respond to ICMP ping requests."
            recommendations.append("Verify routing path and gateway reachability toward destination.")

    elif ping_res and ping_res.get("packet_loss_percent", 0) > 0:
        loss = ping_res.get("packet_loss_percent")
        avg_lat = ping_res.get("avg_latency_ms")
        severity = "MEDIUM" if loss < 25 else "HIGH"
        confidence = 0.85
        summary = f"Network path experienced packet loss ({loss}%) with average round-trip latency of {avg_lat} ms."
        recommendations.append("Investigate potential link congestion or faulty network hardware along the path.")
        recommendations.append("Review interface packet error/drop counters using interface inspection tools.")

    elif ping_res and ping_res.get("avg_latency_ms", 0) > 100:
        avg_lat = ping_res.get("avg_latency_ms")
        severity = "MEDIUM"
        confidence = 0.80
        summary = f"Elevated network latency observed ({avg_lat} ms) toward destination."
        recommendations.append("Check for bandwidth saturation or high route hop distance.")

    elif dns_res and not dns_res.get("resolved", True):
        severity = "HIGH"
        confidence = 0.90
        summary = f"DNS resolution failed for hostname {dns_res.get('hostname')}."
        recommendations.append("Check DNS server configuration in local network adapter.")
        recommendations.append("Verify upstream recursive DNS resolvers (e.g. 8.8.8.8, 1.1.1.1).")

    
    elif ids_prediction == "ATTACK":
        severity = "MEDIUM"
        confidence = 0.65
        summary = (
            "The ML intrusion detection model flagged this network flow "
            "as suspicious. The prediction requires further validation "
            "before malicious activity can be confirmed."
        )
        recommendations.append(
            "Review the flow's endpoints, ports, packet statistics, "
            "and surrounding traffic for corroborating indicators."
        )
        recommendations.append(
            "Check related flows from the same source and investigate "
            "repeated suspicious behavior before escalating."
        )

    elif ids_prediction == "UNAVAILABLE" and not tools_used and not network_ctx:
        severity = "UNKNOWN"
        confidence = 0.30
        summary = (
            "Insufficient evidence: no flow context, usable ML verdict, "
            "or diagnostic tool results were available."
        )
        recommendations.append(
            "Provide a valid flow ID or target host and verify that "
            "flow capture and ML inference are operational."
        )

    else:
        # Healthy status
        severity = "LOW"
        confidence = 0.90
        summary = "All diagnostic checks passed. Target host is reachable and responding within expected latency thresholds."
        recommendations.append("Continue standard network monitoring. No corrective action required.")

    return {
        "status": "COMPLETED",
        "summary": summary,
        "severity": severity,
        "confidence": confidence,
        "evidence": evidence,
        "recommendations": recommendations,
        "diagnosis": summary
    }


# ---------------------------------------------------------------------------
# Routing Condition
# ---------------------------------------------------------------------------
def router_condition(state: DiagnosisState) -> str:
    """Decide whether to execute another tool or finalize diagnosis."""
    action = state.get("next_action")
    if action == "call_tool":
        return "execute_tool"
    return "finalize"


# ---------------------------------------------------------------------------
# Compile LangGraph Workflow
# ---------------------------------------------------------------------------
def build_diagnosis_graph():
    """Build and compile the LangGraph network diagnosis state graph."""
    workflow = StateGraph(DiagnosisState)

    # Add Nodes
    workflow.add_node("load_context", load_context_node)
    workflow.add_node("decide_action", decide_action_node)
    workflow.add_node("execute_tool", execute_tool_node)
    workflow.add_node("finalize", finalize_diagnosis_node)

    # Add Edges
    workflow.add_edge(START, "load_context")
    workflow.add_edge("load_context", "decide_action")

    # Conditional branch from decide_action
    workflow.add_conditional_edges(
        "decide_action",
        router_condition,
        {
            "execute_tool": "execute_tool",
            "finalize": "finalize"
        }
    )

    # After executing a tool, loop back to decide_action
    workflow.add_edge("execute_tool", "decide_action")

    # Finalize goes to END
    workflow.add_edge("finalize", END)

    return workflow.compile()


diagnosis_graph = build_diagnosis_graph()
