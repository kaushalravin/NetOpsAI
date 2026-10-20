import React from 'react';
import { X, AlertTriangle, CheckCircle, Info, Activity, Clock, ShieldAlert } from 'lucide-react';
import { formatTime } from '../utils/format';

const SeverityIcon = ({ severity }) => {
  switch (severity) {
    case 'CRITICAL':
    case 'HIGH':
      return <ShieldAlert size={24} style={{ color: 'var(--critical)' }} />;
    case 'MEDIUM':
      return <AlertTriangle size={24} style={{ color: 'var(--warning)' }} />;
    case 'LOW':
      return <Info size={24} style={{ color: 'var(--info)' }} />;
    case 'UNKNOWN':
    default:
      return <CheckCircle size={24} style={{ color: 'var(--success)' }} />;
  }
};

const SeverityBadge = ({ severity }) => {
  const colorMap = {
    CRITICAL: 'var(--critical)',
    HIGH: 'var(--danger)',
    MEDIUM: 'var(--warning)',
    LOW: 'var(--info)',
    UNKNOWN: 'var(--success)',
  };
  const color = colorMap[severity] || 'var(--text)';
  return (
    <span style={{ 
      backgroundColor: `${color}20`, 
      color, 
      padding: '4px 8px', 
      borderRadius: '4px', 
      fontSize: '12px',
      fontWeight: 'bold',
      letterSpacing: '0.5px'
    }}>
      {severity || 'UNKNOWN'}
    </span>
  );
};

export default function DiagnosisModal({ diagnosis, onClose }) {
  if (!diagnosis) return null;

  return (
    <div className="modal-backdrop" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" style={{ maxWidth: '800px', width: '90%', maxHeight: '90vh', overflowY: 'auto' }}>
        
        <div className="modal-head">
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <SeverityIcon severity={diagnosis.severity} />
            <div>
              <span className="eyebrow">AGENTIC AI DIAGNOSIS</span>
              <h2 style={{ margin: 0, display: 'flex', alignItems: 'center', gap: '10px' }}>
                Diagnosis Report
                <SeverityBadge severity={diagnosis.severity} />
              </h2>
            </div>
          </div>
          <button className="icon-btn" onClick={onClose}><X size={18}/></button>
        </div>

        <div style={{ padding: '0 20px 20px 20px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
          {/* Summary */}
          <div style={{ background: 'var(--surface)', padding: '16px', borderRadius: '8px', borderLeft: '4px solid var(--primary)' }}>
            <h3 style={{ marginTop: 0, fontSize: '14px', color: 'var(--text-muted)', marginBottom: '8px' }}>Executive Summary</h3>
            <p style={{ margin: 0, fontSize: '15px', lineHeight: '1.5' }}>
              {diagnosis.summary || "No summary provided."}
            </p>
            {diagnosis.confidence && (
              <div style={{ marginTop: '12px', fontSize: '12px', color: 'var(--text-muted)' }}>
                Confidence: <strong style={{ color: 'var(--text)' }}>{(diagnosis.confidence * 100).toFixed(0)}%</strong>
              </div>
            )}
          </div>

          {/* Recommendations */}
          <div>
            <h3 style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Activity size={16} /> Recommendations
            </h3>
            {diagnosis.recommendations && diagnosis.recommendations.length > 0 ? (
              <ul style={{ margin: 0, paddingLeft: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {diagnosis.recommendations.map((rec, i) => (
                  <li key={i} style={{ lineHeight: '1.4' }}>{rec}</li>
                ))}
              </ul>
            ) : (
              <p style={{ margin: 0, color: 'var(--text-muted)', fontStyle: 'italic' }}>No specific recommendations.</p>
            )}
          </div>

          {/* Evidence */}
          <div>
            <h3 style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '12px' }}>Collected Evidence</h3>
            {diagnosis.evidence && diagnosis.evidence.length > 0 ? (
              <div style={{ display: 'grid', gap: '8px' }}>
                {diagnosis.evidence.map((ev, i) => (
                  <div key={i} style={{ background: 'var(--bg)', padding: '10px 12px', borderRadius: '4px', border: '1px solid var(--border)', fontSize: '13px' }}>
                    {ev}
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ margin: 0, color: 'var(--text-muted)', fontStyle: 'italic' }}>No evidence collected.</p>
            )}
          </div>

          {/* Execution Steps */}
          <div>
            <h3 style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Clock size={16} /> Agent Execution Steps
            </h3>
            {diagnosis.execution_steps && diagnosis.execution_steps.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                {diagnosis.execution_steps.map((step, i) => (
                  <div key={i} style={{ display: 'flex', gap: '12px', fontSize: '13px', color: 'var(--text-muted)' }}>
                    <span style={{ width: '24px', textAlign: 'right', fontWeight: 'bold' }}>{step.step}.</span>
                    <span>{step.action}</span>
                    {step.target && <span style={{ fontFamily: 'monospace', background: 'var(--surface)', padding: '2px 6px', borderRadius: '4px', fontSize: '11px' }}>{step.target}</span>}
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ margin: 0, color: 'var(--text-muted)', fontStyle: 'italic' }}>No steps recorded.</p>
            )}
          </div>

        </div>

        <div className="modal-foot">
          <span style={{ color: 'var(--text-muted)', fontSize: '12px' }}>
            ID: {diagnosis.diagnosis_id}
          </span>
          <button className="btn secondary" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}
