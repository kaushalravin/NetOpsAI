import React, { useState } from 'react';
import { X, Activity, ArrowDownToLine, ArrowUpFromLine, Clock3, Hash, Network, Server, Cpu } from "lucide-react";
import { formatBytes, formatTime } from "../utils/format";
import { diagnosisService } from "../services/diagnosisService";
import DiagnosisModal from "./DiagnosisModal";

export default function FlowModal({ log, onClose }) {
  const [isDiagnosing, setIsDiagnosing] = useState(false);
  const [diagnosisResult, setDiagnosisResult] = useState(null);
  
  if (!log) return null;
  
  const packets = log.total_forward_packets + log.total_backward_packets || 0;
  const bytes = log.total_length_forward_packets + log.total_length_backward_packets || 0;

  const items = [
    ["Source", log.source_ip, ArrowUpFromLine],
    ["Destination", log.destination_ip, ArrowDownToLine],
    ["Protocol", log.protocol, Network],
    ["Source Port", log.source_port ?? "—", Server],
    ["Destination Port", log.destination_port ?? "—", Server],
    ["Packets", packets.toLocaleString(), Hash],
    ["Total Bytes", formatBytes(bytes), Activity],
    ["Duration", `${log.flow_duration?.toFixed(2) || 0}s`, Clock3]
  ];

  const features = [
    ["Flow Duration", log.flow_duration],
    ["Total Fwd Packets", log.total_forward_packets],
    ["Total Bwd Packets", log.total_backward_packets],
    ["Total Length of Fwd Packets", log.total_length_forward_packets],
    ["Total Length of Bwd Packets", log.total_length_backward_packets],
    ["Fwd Packet Length Mean", log.forward_packet_length_mean],
    ["Bwd Packet Length Mean", log.backward_packet_length_mean],
    ["Flow Bytes/s", log.flow_bytes_per_second],
    ["Flow Packets/s", log.flow_packets_per_second],
    ["Flow IAT Mean", log.flow_iat_mean],
    ["Fwd IAT Mean", log.forward_iat_mean],
    ["Bwd IAT Mean", log.backward_iat_mean],
    ["Fwd PSH Flags", log.forward_psh_flags],
    ["Bwd PSH Flags", log.backward_psh_flags],
    ["Fwd URG Flags", log.forward_urg_flags],
    ["SYN Flag Count", log.syn_flag_count],
    ["ACK Flag Count", log.ack_flag_count],
    ["RST Flag Count", log.rst_flag_count],
    ["FIN Flag Count", log.fin_flag_count],
    ["Average Packet Size", log.average_packet_size],
    ["Active Mean", log.active_mean],
    ["Idle Mean", log.idle_mean],
    ["Destination Port", log.destination_port],
    ["Protocol", log.protocol]
  ];

  const handleDiagnose = async () => {
    try {
      setIsDiagnosing(true);
      const result = await diagnosisService.runDiagnosis(log.id);
      setDiagnosisResult(result);
    } catch (error) {
      console.error("Diagnosis failed", error);
      alert("Failed to run diagnosis. Check console for details.");
    } finally {
      setIsDiagnosing(false);
    }
  };

  return <div className="modal-backdrop" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
    <div className="modal" style={{ maxWidth: '800px', width: '90%' }}>
      <div className="modal-head">
        <div>
          <span className="eyebrow">FLOW DETAILS</span>
          <h2>Network Flow</h2>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button 
            className="btn primary" 
            onClick={handleDiagnose} 
            disabled={isDiagnosing}
            style={{ display: 'flex', alignItems: 'center', gap: '6px', background: 'var(--primary)', color: 'white', padding: '6px 12px', borderRadius: '4px', border: 'none', cursor: isDiagnosing ? 'not-allowed' : 'pointer', fontWeight: 'bold' }}
          >
            <Cpu size={16} />
            {isDiagnosing ? 'Diagnosing...' : 'Diagnose with AI'}
          </button>
          <button className="icon-btn" onClick={onClose}><X size={18}/></button>
        </div>
      </div>
      <div className="flow-grid">{items.map(([label, value, Icon]) => <div className="flow-item" key={label}><Icon size={15}/><span>{label}</span><code>{value}</code></div>)}</div>
      <div
  style={{
    marginTop: "16px",
    padding: "14px",
    border: "1px solid var(--border)",
    borderRadius: "8px",
    background: "var(--surface)",
  }}
>
  <span className="eyebrow">MACHINE LEARNING IDS</span>

  <div
    style={{
      display: "flex",
      flexWrap: "wrap",
      alignItems: "center",
      gap: "12px",
      marginTop: "10px",
    }}
  >
    <strong>
      Verdict: {log.ids_prediction || "UNAVAILABLE"}
    </strong>

    <span>
      Attack probability:{" "}
      {Number.isFinite(log.ids_attack_probability)
        ? `${(log.ids_attack_probability * 100).toFixed(4)}%`
        : "N/A"}
    </span>

    <span>
      Threshold:{" "}
      {Number.isFinite(log.ids_threshold)
        ? log.ids_threshold
        : "N/A"}
    </span>

    <span>
      Model: {log.ids_model_version || "Unknown"}
    </span>
  </div>

  <p style={{ marginBottom: 0, fontSize: "12px", color: "var(--text-muted)" }}>
    This is a flow-level model prediction, not proof of malicious activity.
    An unavailable result means inference did not provide a usable verdict.
  </p>
</div>
      <div style={{ marginTop: '20px' }}>
        <span className="eyebrow">ML FEATURES (24)</span>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '8px', marginTop: '10px' }}>
          {features.map(([label, value]) => (
            <div key={label} style={{ background: 'var(--surface)', padding: '8px', borderRadius: '4px', fontSize: '11px', display: 'flex', justifyContent: 'space-between', border: '1px solid var(--border)' }}>
              <span style={{ color: 'var(--text-muted)' }}>{label}</span>
              <strong style={{ fontFamily: 'monospace' }}>
                {typeof value === 'number' ? (Number.isInteger(value) ? value : value.toFixed(3)) : value}
              </strong>
            </div>
          ))}
        </div>
      </div>

      <div className="flags" style={{ marginTop: '20px' }}><span className="eyebrow">TCP FLAGS</span><div><b>SYN <em>{log.syn_flag_count ?? 0}</em></b><b>ACK <em>{log.ack_flag_count ?? 0}</em></b><b>FIN <em>{log.fin_flag_count ?? 0}</em></b><b className="critical">RST <em>{log.rst_flag_count ?? 0}</em></b></div></div>
      <div className="modal-foot"><span>Captured {formatTime(log.timestamp)}</span><button className="btn secondary" onClick={onClose}>Close</button></div>
    </div>
    
    {diagnosisResult && (
      <DiagnosisModal 
        diagnosis={diagnosisResult} 
        onClose={() => setDiagnosisResult(null)} 
      />
    )}
  </div>;
}