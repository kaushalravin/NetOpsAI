"""
benchmark_agent.py
==================
Purpose: Offline simulation of the LangGraph agentic diagnosis workflow
         using predefined scenarios with deterministic mock tool outputs.
         Does NOT require a running LLM API, MongoDB instance, or network access.

Usage:
    cd <repo_root>
    python benchmarking/scripts/benchmark_agent.py

Outputs:
    benchmarking/results/agent_scenarios.json
    benchmarking/results/agent_metrics.json
"""

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from copy import deepcopy

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = REPO_ROOT / "benchmarking" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ── Inline minimal DiagnosisState and agent logic for offline simulation ──────
# We replicate just enough of the graph logic to simulate it without
# importing the full server application (which needs MongoDB, .env, etc.)

SCENARIOS = [
    {
        "id": "S1",
        "name": "Healthy reachable host",
        "description": "Target host responds normally to ICMP ping with low latency.",
        "input": {"user_query": "diagnose connectivity to 10.0.0.1", "flow_id": None},
        "mock_tools": {
            "ping_host": {
                "success": True, "host": "10.0.0.1",
                "packet_loss_percent": 0.0, "avg_latency_ms": 12.4,
                "packets_sent": 4, "packets_received": 4
            }
        },
        "expected_severity": "LOW",
    },
    {
        "id": "S2",
        "name": "Completely unreachable host",
        "description": "ICMP ping fails; TCP port also times out.",
        "input": {"user_query": "diagnose host 192.168.1.99", "flow_id": None},
        "mock_tools": {
            "ping_host": {
                "success": False, "host": "192.168.1.99",
                "error": "Request timed out"
            },
            "check_port_connectivity": {
                "reachable": False, "host": "192.168.1.99", "port": 80,
                "error": "Connection refused"
            }
        },
        "expected_severity": "HIGH",
    },
    {
        "id": "S3",
        "name": "ICMP-filtered host with open TCP port",
        "description": "Firewall blocks ICMP echo but TCP service is reachable.",
        "input": {"user_query": "diagnose 10.10.0.5 port 443", "flow_id": None},
        "mock_tools": {
            "ping_host": {
                "success": False, "host": "10.10.0.5",
                "error": "ICMP echo filtered"
            },
            "check_port_connectivity": {
                "reachable": True, "host": "10.10.0.5", "port": 443,
                "latency_ms": 8.2
            }
        },
        "expected_severity": "MEDIUM",
    },
    {
        "id": "S4",
        "name": "High-latency path",
        "description": "Host is reachable but latency exceeds 100 ms threshold.",
        "input": {"user_query": "check latency to 8.8.8.8", "flow_id": None},
        "mock_tools": {
            "ping_host": {
                "success": True, "host": "8.8.8.8",
                "packet_loss_percent": 0.0, "avg_latency_ms": 185.3,
                "packets_sent": 4, "packets_received": 4
            },
            "traceroute_host": {
                "success": True, "host": "8.8.8.8",
                "hops_completed": 12,
                "hops": [{"hop": i, "ip": f"10.0.{i}.1", "rtt_ms": 15.0 * i}
                         for i in range(1, 13)]
            }
        },
        "expected_severity": "MEDIUM",
    },
    {
        "id": "S5",
        "name": "DNS resolution failure",
        "description": "Hostname target fails DNS lookup.",
        "input": {"user_query": "dns resolution failing for badhost.internal", "flow_id": None},
        "mock_tools": {
            "ping_host": {
                "success": False, "host": "badhost.internal",
                "error": "Name resolution failed"
            },
            "dns_lookup": {
                "resolved": False, "hostname": "badhost.internal",
                "error": "NXDOMAIN — hostname not found in DNS"
            }
        },
        "expected_severity": "HIGH",
    },
    {
        "id": "S6",
        "name": "IDS-flagged flow with reachable host",
        "description": "Flow document shows ids_prediction=ATTACK; host still responds to ping.",
        "input": {"user_query": "investigate flagged flow", "flow_id": "mock-flow-001"},
        "mock_flow_doc": {
            "source_ip": "10.1.1.100", "destination_ip": "203.0.113.45",
            "destination_port": 4444, "protocol": "TCP",
            "flow_duration": 0.12, "total_forward_packets": 42,
            "total_backward_packets": 5, "flow_bytes_per_second": 120400,
            "flow_iat_mean": 0.0028,
            "ids_prediction": "ATTACK", "ids_attack_probability": 0.89,
            "ids_threshold": 0.25, "ids_model_version": "v3_grouped"
        },
        "mock_tools": {
            "ping_host": {
                "success": True, "host": "203.0.113.45",
                "packet_loss_percent": 0.0, "avg_latency_ms": 22.1,
                "packets_sent": 4, "packets_received": 4
            },
            "check_port_connectivity": {
                "reachable": True, "host": "203.0.113.45", "port": 4444,
                "latency_ms": 21.8
            }
        },
        "expected_severity": "MEDIUM",
    },
]


def simulate_agent(scenario: Dict) -> Dict:
    """
    Simulate the LangGraph diagnosis workflow deterministically.
    Mirrors the logic in server/app/agent/graph.py using mock tool results.
    """
    query    = scenario["input"].get("user_query", "")
    flow_doc = scenario.get("mock_flow_doc")
    mock_t   = scenario.get("mock_tools", {})
    dest_ip  = None

    # Load context (Node 1 equivalent)
    ids_prediction = "UNAVAILABLE"
    if flow_doc:
        dest_ip = flow_doc.get("destination_ip")
        ids_prediction = str(flow_doc.get("ids_prediction", "UNAVAILABLE")).upper()
    else:
        # Extract IP from query
        words = [w.strip("?,.:;'\"") for w in query.split()]
        for w in words:
            if "." in w and len(w) > 3 and not w.endswith("."):
                dest_ip = w
                break

    tools_used: List[str] = []
    tool_results: List[Dict] = []
    findings: List[str] = []
    evidence: List[str] = []
    execution_steps: List[str] = []
    iteration = 0
    MAX_STEPS = 6

    # Simulate decide_action → execute_tool loop
    while iteration < MAX_STEPS:
        # Decide action (mirrors decide_action_node logic)
        next_tool = None

        if not dest_ip:
            if "inspect_network_interfaces" not in tools_used:
                next_tool = "inspect_network_interfaces"
            elif "inspect_routing_table" not in tools_used:
                next_tool = "inspect_routing_table"
            else:
                break
        else:
            ping_res = next((r["result"] for r in tool_results if r["tool"] == "ping_host"), None)
            has_loss = ping_res and ping_res.get("packet_loss_percent", 0) > 0 if ping_res else False
            high_lat = ping_res and ping_res.get("avg_latency_ms", 0) > 100.0 if ping_res else False
            ping_failed = ping_res and not ping_res.get("success", False) if ping_res else False

            if "ping_host" not in tools_used:
                next_tool = "ping_host"
            elif (ping_failed or has_loss or high_lat) and "traceroute_host" not in tools_used:
                next_tool = "traceroute_host"
            elif dest_ip and "check_port_connectivity" not in tools_used and \
                    (flow_doc and flow_doc.get("destination_port") or "port" in query.lower()):
                next_tool = "check_port_connectivity"
            elif ("dns" in query.lower() or not dest_ip.replace(".", "").isdigit()) \
                    and "dns_lookup" not in tools_used:
                next_tool = "dns_lookup"
            elif "inspect_routing_table" not in tools_used and (ping_failed or has_loss):
                next_tool = "inspect_routing_table"
            else:
                break

        if not next_tool:
            break

        # Execute tool (Node 3 equivalent)
        iteration += 1
        tools_used.append(next_tool)
        execution_steps.append(f"Step {iteration}: {next_tool}")

        # Get mock result
        if next_tool in mock_t:
            res = deepcopy(mock_t[next_tool])
        else:
            res = {"success": True, "note": "mock default — tool not in scenario"}

        tool_results.append({"tool": next_tool, "result": res})

        # Derive evidence (mirrors execute_tool_node)
        if next_tool == "ping_host":
            if res.get("success"):
                evidence.append(
                    f"ICMP ping to {res.get('host')}: "
                    f"{res.get('packet_loss_percent', 0)}% loss, "
                    f"{res.get('avg_latency_ms', 0)} ms avg RTT.")
                if res.get("packet_loss_percent", 0) > 0 or res.get("avg_latency_ms", 0) > 100:
                    findings.append(
                        f"Degraded connectivity to {res.get('host')}.")
                else:
                    findings.append(
                        f"Host {res.get('host')} reachable with normal latency.")
            else:
                evidence.append(f"ICMP ping to {res.get('host', dest_ip)} failed: {res.get('error')}")
                findings.append(f"Destination {res.get('host', dest_ip)} not responding to ping.")

        elif next_tool == "traceroute_host":
            if res.get("success"):
                hops = res.get("hops_completed", 0)
                evidence.append(f"Traceroute: {hops} hops traced toward {res.get('host')}.")
                findings.append(f"Route traced ({hops} hops).")

        elif next_tool == "check_port_connectivity":
            if res.get("reachable"):
                evidence.append(
                    f"Port {res.get('port')} on {res.get('host')} open "
                    f"(connect time: {res.get('latency_ms', 0)} ms).")
                findings.append(f"Port {res.get('port')} is responding.")
            else:
                evidence.append(
                    f"Port {res.get('port', '?')} on {res.get('host', dest_ip)}: "
                    f"connection refused.")
                findings.append(f"Port {res.get('port', '?')} unreachable.")

        elif next_tool == "dns_lookup":
            if res.get("resolved"):
                evidence.append(
                    f"DNS resolved {res.get('hostname')} → {', '.join(res.get('addresses', []))}")
                findings.append(f"DNS functional for {res.get('hostname')}.")
            else:
                evidence.append(
                    f"DNS lookup for {res.get('hostname')} failed: {res.get('error')}")
                findings.append(f"DNS failure for {res.get('hostname')}.")

    # Finalize (Node 4 equivalent) — mirrors finalize_diagnosis_node logic
    ping_res  = next((r["result"] for r in tool_results if r["tool"] == "ping_host"), None)
    port_res  = next((r["result"] for r in tool_results if r["tool"] == "check_port_connectivity"), None)
    dns_res   = next((r["result"] for r in tool_results if r["tool"] == "dns_lookup"), None)

    severity = "LOW"
    confidence = 0.85
    summary = "All diagnostic checks passed. No issues detected."
    recommendations: List[str] = []

    if ping_res and not ping_res.get("success") and port_res and not port_res.get("reachable"):
        severity = "HIGH"; confidence = 0.90
        summary = (f"Destination {ping_res.get('host', dest_ip)} completely unreachable "
                   "(ICMP and TCP both failed).")
        recommendations += ["Verify routing and firewall rules to destination.",
                             "Check host power and gateway connectivity."]
    elif ping_res and not ping_res.get("success"):
        if port_res and port_res.get("reachable"):
            severity = "MEDIUM"; confidence = 0.85
            summary = (f"ICMP blocked by firewall; TCP port {port_res.get('port')} is open.")
            recommendations.append("Confirm ICMP policy on upstream firewall.")
        else:
            severity = "HIGH"; confidence = 0.80
            summary = f"Host {ping_res.get('host', dest_ip)} not responding to ICMP."
            recommendations.append("Verify routing and gateway reachability.")
    elif ping_res and ping_res.get("avg_latency_ms", 0) > 100:
        severity = "MEDIUM"; confidence = 0.80
        summary = (f"Elevated latency: {ping_res.get('avg_latency_ms')} ms avg RTT.")
        recommendations.append("Investigate congestion or excessive hop count.")
    elif dns_res and not dns_res.get("resolved"):
        severity = "HIGH"; confidence = 0.90
        summary = f"DNS resolution failure for {dns_res.get('hostname')}."
        recommendations += ["Check DNS server config.",
                             "Verify upstream resolvers (8.8.8.8, 1.1.1.1)."]
    elif ids_prediction == "ATTACK":
        severity = "MEDIUM"; confidence = 0.65
        summary = ("ML IDS flagged this flow as suspicious. "
                   "Pending manual validation.")
        recommendations += ["Review flow endpoints and packet statistics.",
                             "Check related flows from same source before escalating."]
    else:
        severity = "LOW"; confidence = 0.90
        summary = "Target reachable with acceptable latency. No issues detected."
        recommendations.append("Continue standard monitoring.")

    if flow_doc:
        evidence.insert(0,
            f"ML IDS: {ids_prediction}; "
            f"attack probability={flow_doc.get('ids_attack_probability', 'N/A')}; "
            f"model={flow_doc.get('ids_model_version', '?')}.")

    return {
        "scenario_id": scenario["id"],
        "scenario_name": scenario["name"],
        "input_query": query,
        "flow_id": scenario["input"].get("flow_id"),
        "has_flow_doc": flow_doc is not None,
        "tools_called": tools_used,
        "tool_call_count": len(tools_used),
        "execution_steps": execution_steps,
        "evidence": evidence,
        "findings": findings,
        "severity": severity,
        "confidence": confidence,
        "summary": summary,
        "recommendations": recommendations,
        "ids_prediction": ids_prediction,
        "expected_severity": scenario["expected_severity"],
        "severity_match": severity == scenario["expected_severity"],
    }


# ── Run all scenarios ─────────────────────────────────────────────────────────
print("\n========== Agentic Diagnosis Simulation ==========")
scenario_results = []
latencies_ms = []

for sc in SCENARIOS:
    t0 = time.perf_counter()
    result = simulate_agent(sc)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    result["latency_ms"] = round(elapsed_ms, 2)
    latencies_ms.append(elapsed_ms)

    match = "PASS" if result["severity_match"] else "FAIL"
    print(f"  [{match}] {sc['id']} {sc['name'][:40]:40s} "
          f"severity={result['severity']:<8} tools={result['tool_call_count']} "
          f"latency={elapsed_ms:.1f} ms")

    scenario_results.append(result)

# ── Aggregate metrics ──────────────────────────────────────────────────────────
correct = sum(1 for r in scenario_results if r["severity_match"])
total   = len(scenario_results)
avg_tools = sum(r["tool_call_count"] for r in scenario_results) / total
avg_lat   = sum(latencies_ms) / len(latencies_ms)

import numpy as np
metrics = {
    "total_scenarios": total,
    "severity_match_count": correct,
    "severity_match_rate": correct / total,
    "avg_tool_calls_per_diagnosis": avg_tools,
    "avg_latency_ms": avg_lat,
    "evaluation_note": (
        "Offline simulation with predefined mock tool outputs. "
        "Latency measures Python logic only (no network I/O, no LLM API calls). "
        "Severity match uses predefined expected outcomes as ground truth. "
        "Results cannot be generalized without live-network testing."
    ),
    "severity_breakdown": {
        sev: sum(1 for r in scenario_results if r["severity"] == sev)
        for sev in ["LOW", "MEDIUM", "HIGH", "CRITICAL", "UNKNOWN"]
    }
}

print(f"\nSummary: {correct}/{total} severity labels matched expected values.")
print(f"Avg tools per diagnosis: {avg_tools:.1f}")
print(f"Avg simulated latency  : {avg_lat:.2f} ms")

# ── Save results ──────────────────────────────────────────────────────────────
(RESULTS_DIR / "agent_scenarios.json").write_text(
    json.dumps(scenario_results, indent=2))
(RESULTS_DIR / "agent_metrics.json").write_text(
    json.dumps(metrics, indent=2))
print(f"\nSaved: agent_scenarios.json, agent_metrics.json")
print("Agent simulation complete.")
