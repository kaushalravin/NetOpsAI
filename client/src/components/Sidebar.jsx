import { Activity, BarChart3, FileSearch, Network, ShieldCheck } from "lucide-react";
import { NavLink } from "react-router-dom";
import { useMonitoring } from "../context/MonitoringContext";

const links = [
  { to: "/dashboard", label: "Dashboard", icon: BarChart3 },
  { to: "/live-traffic", label: "Live Traffic", icon: Activity },
  { to: "/logs", label: "Network Logs", icon: FileSearch }
];

export default function Sidebar() {
  const { status, interfaceName } = useMonitoring();
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark"><ShieldCheck size={19} /></div>
        <div><strong>NetGuard</strong><span>AI MONITOR</span></div>
      </div>
      <div className="nav-section">
        <span className="eyebrow">OPERATIONS</span>
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to} className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
            <Icon size={18} /><span>{label}</span>
          </NavLink>
        ))}
      </div>
      <div className="sidebar-status">
        <div className={`status-dot ${status === "running" ? "live" : ""}`} />
        <div><span>{status === "running" ? "MONITORING ACTIVE" : "MONITORING STOPPED"}</span><small>{interfaceName || "No interface selected"}</small></div>
      </div>
      <div className="sidebar-footer"><Network size={14} /> NetOpsAI · Review 1</div>
    </aside>
  );
}