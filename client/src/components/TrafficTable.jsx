
import { ChevronRight } from "lucide-react";
import { formatBytes, formatTime } from "../utils/format";

function Badge({ protocol }) {
  return (
    <span className={`protocol ${(protocol || "unknown").toLowerCase()}`}>
      {protocol || "Unknown"}
    </span>
  );
}

function IDSBadge({ prediction }) {
  const status = ["ATTACK", "BENIGN", "UNAVAILABLE"].includes(prediction)
    ? prediction
    : "UNAVAILABLE";

  const styles = {
    ATTACK: {
      color: "#dc2626",
      background: "rgba(220, 38, 38, 0.12)",
    },
    BENIGN: {
      color: "#16a34a",
      background: "rgba(22, 163, 74, 0.12)",
    },
    UNAVAILABLE: {
      color: "var(--text-muted)",
      background: "var(--surface)",
    },
  };

  return (
    <span
      title={`Flow-level IDS verdict: ${status}`}
      style={{
        ...styles[status],
        padding: "4px 7px",
        borderRadius: "5px",
        fontSize: "10px",
        fontWeight: 700,
        whiteSpace: "nowrap",
      }}
    >
      {status}
    </span>
  );
}

export default function TrafficTable({ logs = [], onSelect, compact = false }) {
  return (
    <div className="table-wrap">
      <table className="traffic-table">
        <thead>
          <tr>
            <th>TIME</th>
            <th>SOURCE</th>
            <th>DESTINATION</th>
            <th>PROTOCOL</th>
            <th>PACKETS</th>
            <th>BYTES</th>
            <th>RATE</th>
            <th>ML VERDICT</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {logs.map((log) => {
            const packets =
              (log.total_forward_packets || 0) +
              (log.total_backward_packets || 0);
            const bytes =
              (log.total_length_forward_packets || 0) +
              (log.total_length_backward_packets || 0);
            const rate = Number(log.flow_packets_per_second || 0).toFixed(1);
            const probability = log.ids_attack_probability;

            return (
              <tr
                key={log.id}
                onClick={() => onSelect?.(log)}
                style={{ cursor: onSelect ? "pointer" : "default" }}
              >
                <td><code>{formatTime(log.timestamp)}</code></td>
                <td>
                  <code>{log.source_ip}</code>
                  {log.source_port != null && <small>:{log.source_port}</small>}
                </td>
                <td>
                  <code>{log.destination_ip}</code>
                  {log.destination_port != null && (
                    <small>:{log.destination_port}</small>
                  )}
                </td>
                <td><Badge protocol={log.protocol} /></td>
                <td className="num">{packets.toLocaleString()}</td>
                <td className="num">{formatBytes(bytes)}</td>
                <td className="num">{rate}/s</td>
                <td>
                  <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
                    <IDSBadge prediction={log.ids_prediction} />
                    {Number.isFinite(probability) && (
                      <small title="Model-estimated attack probability">
                        {(probability * 100).toFixed(1)}% attack probability
                      </small>
                    )}
                  </div>
                </td>
                <td><ChevronRight size={15} /></td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {logs.length === 0 && (
        <div style={{ padding: 20, textAlign: "center", color: "var(--text-muted)" }}>
          No traffic flows available.
        </div>
      )}
    </div>
  );
}
