import { Activity, Bell, ChevronRight, Circle } from "lucide-react";
import { useLocation } from "react-router-dom";
import { useMonitoring } from "../context/MonitoringContext";

export default function Navbar() {
  const { pathname } = useLocation();
  const { status, interfaceName } = useMonitoring();
  const label = pathname.includes("live") ? "Live Traffic" : pathname.includes("logs") ? "Network Logs" : "Dashboard";
  return (
    <header className="topbar">
      <div className="crumb"><span>NETOPS</span><ChevronRight size={14} /><b>{label}</b></div>
      <div className="top-actions">
        <div className="monitor-pill">
          <span className={`pulse ${status === "running" ? "on" : ""}`} />
          <span>{status === "running" ? "Monitoring Active" : "Monitoring Standby"}</span>
          {interfaceName && <code>{interfaceName}</code>}
        </div>
        <button className="icon-btn" title="Notifications"><Bell size={17} /></button>
        <div className="live-tag"><Circle size={7} fill="currentColor" /> LIVE</div>
      </div>
    </header>
  );
}