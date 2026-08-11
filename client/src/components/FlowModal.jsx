import { X, Activity, ArrowDownToLine, ArrowUpFromLine, Clock3, Hash, Network, Server } from "lucide-react";
import { formatBytes, formatTime } from "../utils/format";

export default function FlowModal({ log, onClose }) {
  if (!log) return null;
  const items = [
    ["Source", log.source_ip, ArrowUpFromLine],
    ["Destination", log.destination_ip, ArrowDownToLine],
    ["Protocol", log.protocol, Network],
    ["Source Port", log.source_port ?? "—", Server],
    ["Destination Port", log.destination_port ?? "—", Server],
    ["Packets", log.packet_count.toLocaleString(), Hash],
    ["Total Bytes", formatBytes(log.total_bytes), Activity],
    ["Duration", `${log.duration_seconds}s`, Clock3]
  ];
  return <div className="modal-backdrop" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
    <div className="modal">
      <div className="modal-head"><div><span className="eyebrow">FLOW DETAILS</span><h2>Network Flow</h2></div><button className="icon-btn" onClick={onClose}><X size={18}/></button></div>
      <div className="flow-grid">{items.map(([label, value, Icon]) => <div className="flow-item" key={label}><Icon size={15}/><span>{label}</span><code>{value}</code></div>)}</div>
      <div className="flags"><span className="eyebrow">TCP FLAGS</span><div><b>SYN <em>{log.tcp_flags?.syn ?? 0}</em></b><b>ACK <em>{log.tcp_flags?.ack ?? 0}</em></b><b>FIN <em>{log.tcp_flags?.fin ?? 0}</em></b><b className="critical">RST <em>{log.tcp_flags?.rst ?? 0}</em></b></div></div>
      <div className="modal-foot"><span>Captured {formatTime(log.timestamp)}</span><button className="btn secondary" onClick={onClose}>Close</button></div>
    </div>
  </div>;
}