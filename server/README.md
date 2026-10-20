# NetOpsAI Backend

The backend of the NetOpsAI project handles network monitoring, flow processing, packet capturing, feature extraction for ML, and **Agentic AI Diagnosis**.

## Agentic AI Architecture

The Agentic AI diagnosis system uses [LangGraph](https://python.langchain.com/docs/langgraph) to orchestrate a multi-step reasoning workflow for network troubleshooting. 

The architecture consists of:
1. **Diagnosis API** (`/api/diagnosis`): The entry point for the frontend to submit network flows or generic queries for diagnosis.
2. **Diagnosis Service** (`diagnosis_service.py`): Mediates between the REST API, MongoDB, and the LangGraph workflow.
3. **LangGraph Agent** (`graph.py`): A state machine that iterates through deciding what to do, calling tools, and synthesizing the final diagnosis.
4. **Tool Registry** (`tool_registry.py`): A centralized registry of all allowed capabilities the agent can use.

## Diagnosis Workflow

When a diagnosis is requested:
1. **Context Gathering**: If a `flow_id` is provided, the flow's features (IPs, ports, flags, etc.) are fetched from MongoDB.
2. **State Initialization**: The initial `DiagnosisState` is constructed.
3. **Decision Phase**: The agent uses an LLM (via OpenAI API) to evaluate the evidence and decide whether to call a tool or finalize.
4. **Tool Execution Phase**: If a tool is requested, the system executes it in a sandboxed, read-only manner.
5. **Iteration**: Steps 3 and 4 repeat until the agent finalizes the diagnosis or reaches `MAX_DIAGNOSIS_STEPS`.
6. **Synthesis Phase**: The agent synthesizes all evidence, findings, and context into a structured report (Severity, Summary, Confidence, Recommendations).
7. **Persistence**: The result is saved to the `diagnosis_results` MongoDB collection.

## Available Tools

The agent is strictly sandboxed. It can only use pre-registered tools.

### Network Diagnostic Tools
- `ping_host`: Send ICMP ping.
- `traceroute_host`: Perform UDP/ICMP traceroute.
- `check_port_connectivity`: Test TCP/UDP port reachability.
- `dns_lookup`: Resolve hostnames and reverse DNS.
- `inspect_routing_table`: View system routing table (read-only).
- `inspect_network_interfaces`: View interface configurations (read-only).
- `inspect_connections`: View active network connections (read-only).
- `check_firewall_status`: View firewall rules (read-only).
- `inspect_process`: View process networking details (read-only).
- `inspect_service_status`: View system service status (read-only).

### MongoDB Data Access Tools
- `get_flow_by_id`: Retrieve specific flow details.
- `get_recent_flows`: Get latest network flows.
- `get_flows_by_ip`: Search flows by IP address.
- `get_flows_by_port`: Search flows by port number.
- `get_high_traffic_flows`: Identify top bandwidth consumers.
- `get_flows_with_errors`: Find flows with RST/FIN flags.
- `get_network_stats`: Retrieve general network statistics.
- `get_active_monitoring_status`: Check if capture is running.

## Tool Safety Model

The agent operates under a strict **Zero-Trust** safety model:
- **Read-Only Operations**: All tools only perform read/inspection operations. 
- **No Command Injection**: Subprocess calls use argument lists `[]` rather than `shell=True`. 
- **Input Validation**: All tool arguments are validated using strict Pydantic schemas.
- **Timeouts**: Every tool has a hard timeout to prevent blocking.
- **Iteration Limit**: The graph execution is capped at `MAX_DIAGNOSIS_STEPS` (default: 5) to prevent infinite loops.
- **Resource Constraints**: Tools limit output size and iteration counts (e.g., max 4 pings, max 15 hops).

## Environment Variables

The agent requires the following environment variables in `.env`:
- `GEMINI_API_KEY`: API key for the Gemini LLM.
- `LLM_MODEL_NAME`: The model to use (default: `gemini-1.5-pro`).
- `MAX_DIAGNOSIS_STEPS`: Max allowed steps for the agent (default: 5).
- `TOOL_TIMEOUT_SECONDS`: Global tool execution timeout (default: 30).
- `MONGODB_URI`: MongoDB connection string.
- `MONGODB_DATABASE`: The database name.

## API Endpoints

### `POST /api/diagnosis`
Run a diagnosis.
```json
{
  "flow_id": "66b8a12366b8a12366b8a123",
  "query": "Optional query"
}
```

### `GET /api/diagnosis/{diagnosis_id}`
Retrieve a completed diagnosis by ID.

### `GET /api/diagnosis`
Get history of recent diagnoses. Supports `?limit=20`.

## MongoDB Diagnosis Schema

Diagnoses are stored in the `diagnosis_results` collection:
```json
{
  "_id": "ObjectId",
  "diagnosis_id": "diag_a1b2c3d4",
  "flow_id": "66b8a12366b8a12366b8a123",
  "status": "COMPLETED",
  "severity": "MEDIUM",
  "confidence": 0.85,
  "summary": "High latency observed to 142.250.195.14.",
  "evidence": ["Ping returned 150ms latency."],
  "tools_used": ["ping_host"],
  "recommendations": ["Check uplink utilization."],
  "execution_steps": [
    {"step": 1, "action": "Executed ping_host", "target": "142.250.195.14"}
  ],
  "created_at": "2026-10-08T14:30:00Z"
}
```

## How to Run the Agent Locally

1. Create and activate a Python virtual environment.
2. Install requirements: `pip install -r requirements.txt`.
3. Set environment variables (or create a `.env` file).
4. Ensure MongoDB is running locally.
5. Run the server: `python run.py`.
6. Access the frontend to click "Diagnose with AI" on a network flow, or interact via API directly.

## Known Platform Limitations

- **Cross-Platform Tooling**: Some network tools (like `ping` or `traceroute`) have different arguments on Windows vs. Linux. The tools attempt cross-platform compatibility, but edge cases may exist.
- **Permissions**: Packet capturing and some deep inspection tools (like `netstat -ab` on Windows or `netstat -p` on Linux) may require administrative/root privileges to execute fully.
- **Traceroute**: Native Python traceroute using scapy is complex to run without privileges, so standard system traceroute binaries are used when available.
