import { useEffect, useState } from "react";
import { Play, Square, Radio, RefreshCw } from "lucide-react";
import { getLogs } from "../services/logsService";
import { useMonitoring } from "../context/MonitoringContext";
import TrafficTable from "../components/TrafficTable";
import FlowModal from "../components/FlowModal";
import { EmptyState, LoadingState } from "../components/State";

export default function LiveTraffic(){
  const {status,interfaces,interfaceName,start,stop,loading}=useMonitoring();
  const [selectedInterface,setSelectedInterface]=useState(interfaceName||"");
  const [logs,setLogs]=useState([]),[selected,setSelected]=useState(null),[loadingLogs,setLoadingLogs]=useState(true);
  useEffect(()=>{if(interfaceName)setSelectedInterface(interfaceName)},[interfaceName]);
  const refresh=async()=>{setLoadingLogs(true);setLogs(await getLogs({}));setLoadingLogs(false)};
  useEffect(()=>{refresh();const id=setInterval(refresh,status==="running"?3000:7000);return()=>clearInterval(id)},[status]);
  const active=status==="running";
  return <div>
    <div className="page-heading"><div><span className="eyebrow">PACKET CAPTURE</span><h1>Live Traffic</h1><p>Inspect network flows as they are captured.</p></div><div className={`big-status ${active?"active":""}`}><i/>{active?"MONITORING ACTIVE":"MONITORING STOPPED"}</div></div>
    <section className="control-panel">
      <div className="control-block"><label>NETWORK INTERFACE</label><select value={selectedInterface} onChange={e=>setSelectedInterface(e.target.value)} disabled={active}><option value="">Select interface</option>{interfaces.map(x=><option key={x.name} value={x.name}>{x.name} — {x.description}</option>)}</select></div>
      <div className="control-actions">{!active?<button className="btn primary" disabled={!selectedInterface||loading} onClick={()=>start(selectedInterface)}><Play size={16} fill="currentColor"/>{loading?"Starting…":"Start Monitoring"}</button>:<button className="btn danger" disabled={loading} onClick={stop}><Square size={15} fill="currentColor"/>{loading?"Stopping…":"Stop Monitoring"}</button>}<button className="icon-btn" onClick={refresh} title="Refresh"><RefreshCw size={16}/></button></div>
    </section>
    <section className="panel table-panel"><div className="panel-head"><div><span className="eyebrow">LIVE NETWORK TRAFFIC</span><h2>{active?"Capturing flows":"Awaiting capture"}</h2></div><div className="table-meta"><Radio size={14}/>{logs.length} flows</div></div>{active ? (loadingLogs?<LoadingState text="Loading live traffic…" />:logs.length?<TrafficTable logs={logs} onSelect={setSelected}/>:<EmptyState text="No network traffic recorded yet." />) : <EmptyState text="Monitoring is stopped. Start monitoring to begin capturing live traffic." />}</section>
    <FlowModal log={selected} onClose={()=>setSelected(null)}/>
  </div>
}