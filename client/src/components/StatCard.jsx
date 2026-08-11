import { ArrowDownRight, ArrowUpRight } from "lucide-react";

export default function StatCard({ label, value, unit, icon: Icon, trend }) {
  return (
    <div className="stat-card">
      <div className="stat-top"><span>{label}</span><div className="stat-icon"><Icon size={17} /></div></div>
      <div className="stat-value">{value}<small>{unit}</small></div>
      {trend && <div className={`trend ${trend.startsWith("-") ? "down" : ""}`}>{trend.startsWith("-") ? <ArrowDownRight size={14}/> : <ArrowUpRight size={14}/>} {trend.replace("-", "")} vs last sample</div>}
    </div>
  );
}