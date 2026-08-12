import { useEffect, useState } from "react";
import { Activity, Gauge, Network, Radio, RefreshCw } from "lucide-react";
import { getCurrentStats, getProtocolStats, getTopSources, getTrafficStats } from "../services/statsService";
import { getLogs } from "../services/logsService";
import { useMonitoring } from "../context/MonitoringContext";
import StatCard from "../components/StatCard";
import TrafficTable from "../components/TrafficTable";
import FlowModal from "../components/FlowModal";
import { TrafficChart, ProtocolChart, TopSources, getProtocolColor } from "../components/Charts";
import { LoadingState } from "../components/State";
import { formatBytes } from "../utils/format";

export default function Dashboard() {
  const { status } = useMonitoring();
  const [stats,setStats]=useState(null), [traffic,setTraffic]=useState([]), [protocols,setProtocols]=useState({}), [sources,setSources]=useState([]), [logs,setLogs]=useState([]), [selected,setSelected]=useState(null);
  const refresh = async () => { const [s,t,p,src,l]=await Promise.all([getCurrentStats(),getTrafficStats(),getProtocolStats(),getTopSources(),getLogs({})]); setStats(s);setTraffic(t);setProtocols(p);setSources(src);setLogs(l.slice(0,5)); };
  useEffect(()=>{refresh(); const id=setInterval(refresh, status==="running"?2000:6000); return()=>clearInterval(id)},[status]);
  if(!stats) return <LoadingState text="Initializing network overview…" />;
  return <div>
    <div className="page-heading"><div><span className="eyebrow">NETWORK OPERATIONS</span><h1>Overview</h1><p>Real-time visibility across your monitored network.</p></div><button className="btn secondary" onClick={refresh}><RefreshCw size={15}/> Refresh</button></div>
    <div className="stats-grid">
      <StatCard label="Packets / Sec" value={stats.packets_per_second.toLocaleString()} unit="" icon={Activity} trend="+8.4%"/>
      <StatCard label="Bandwidth" value={formatBytes(stats.bytes_per_second)} unit="/s" icon={Gauge} trend="+4.1%"/>
      <StatCard label="Active Flows" value={stats.active_flows.toLocaleString()} unit="" icon={Radio} trend="+2.7%"/>
      <StatCard label="Source IPs" value={stats.unique_source_ips.toLocaleString()} unit="" icon={Network} trend="-1.2%"/>
    </div>
    <div className="section-grid">
      <section className="panel wide"><div className="panel-head"><div><span className="eyebrow">TRAFFIC ACTIVITY</span><h2>Packet throughput</h2></div><span className="live-mini"><i/> LIVE · 20s</span></div><TrafficChart data={traffic}/></section>
      <section className="panel"><div className="panel-head"><div><span className="eyebrow">PROTOCOL MIX</span><h2>Distribution</h2></div></div><div className="chart-with-legend"><ProtocolChart data={protocols}/><div className="legend">{Object.entries(protocols).map(([k,v], i)=><span key={k}><i className="legend-dot" style={{background: getProtocolColor(k, i)}}/>{k}<b>{v}%</b></span>)}</div></div></section>
      <section className="panel"><div className="panel-head"><div><span className="eyebrow">TOP SOURCES</span><h2>Most active IPs</h2></div></div><TopSources data={sources}/></section>
      <section className="panel wide"><div className="panel-head"><div><span className="eyebrow">LATEST FLOWS</span><h2>Recent network activity</h2></div><a href="/live-traffic" className="text-link">View live traffic →</a></div><TrafficTable logs={logs} onSelect={setSelected}/></section>
    </div>
    <FlowModal log={selected} onClose={()=>setSelected(null)}/>
  </div>;
}