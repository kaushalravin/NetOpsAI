import { ChevronRight } from "lucide-react";
import { formatBytes, formatTime } from "../utils/format";

function Badge({ protocol }) {
  return <span className={`protocol ${protocol.toLowerCase()}`}>{protocol}</span>;
}

export default function TrafficTable({ logs, onSelect, compact = false }) {
  return (
    <div className="table-wrap">
      <table className="traffic-table">
        <thead><tr><th>TIME</th><th>SOURCE</th><th>DESTINATION</th><th>PROTOCOL</th><th>PACKETS</th><th>BYTES</th><th>RATE</th><th></th></tr></thead>
        <tbody>
          {logs.map((log) => (
            <tr key={log.id} onClick={() => onSelect?.(log)}>
              <td><code>{formatTime(log.timestamp)}</code></td>
              <td><code>{log.source_ip}</code>{log.source_port && <small>:{log.source_port}</small>}</td>
              <td><code>{log.destination_ip}</code>{log.destination_port && <small>:{log.destination_port}</small>}</td>
              <td><Badge protocol={log.protocol}/></td>
              <td className="num">{log.packet_count.toLocaleString()}</td>
              <td className="num">{formatBytes(log.total_bytes)}</td>
              <td className="num">{log.packets_per_second}/s</td>
              <td><ChevronRight size={15}/></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}