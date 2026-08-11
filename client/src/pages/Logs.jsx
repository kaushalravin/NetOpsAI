import { useEffect, useMemo, useState } from "react";
import { Search, SlidersHorizontal, ChevronLeft, ChevronRight } from "lucide-react";
import { getLogs } from "../services/logsService";
import TrafficTable from "../components/TrafficTable";
import FlowModal from "../components/FlowModal";
import { LoadingState, EmptyState } from "../components/State";

const PAGE_SIZE = 10;

export default function Logs(){
  const [logs,setLogs]=useState([]),[protocol,setProtocol]=useState("All"),[search,setSearch]=useState(""),[selected,setSelected]=useState(null),[loading,setLoading]=useState(true),[page,setPage]=useState(1);

  const refresh=async()=>{
    setLoading(true);
    setPage(1);
    setLogs(await getLogs({protocol,source_ip:search}));
    setLoading(false);
  };

  useEffect(()=>{
    const id=setTimeout(refresh,180);
    return()=>clearTimeout(id)
  },[protocol,search]);

  const totalPages=Math.max(1,Math.ceil(logs.length/PAGE_SIZE));
  const shown=useMemo(()=>{
    const start=(page-1)*PAGE_SIZE;
    return logs.slice(start,start+PAGE_SIZE);
  },[logs,page]);

  useEffect(()=>{
    if(page>totalPages) setPage(totalPages);
  },[page,totalPages]);

  const from=logs.length ? (page-1)*PAGE_SIZE+1 : 0;
  const to=Math.min(page*PAGE_SIZE,logs.length);

  return <div>
    <div className="page-heading">
      <div><span className="eyebrow">HISTORICAL INSPECTION</span><h1>Network Logs</h1><p>Search and inspect captured network flows.</p></div>
    </div>

    <section className="panel filters-panel">
      <div className="filter-title"><SlidersHorizontal size={16}/> FILTERS</div>
      <div className="filters">
        <div className="search-box"><Search size={16}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search source IP…"/></div>
        <select value={protocol} onChange={e=>setProtocol(e.target.value)}><option>All</option><option>TCP</option><option>UDP</option><option>ICMP</option></select>
        <button className="btn secondary" onClick={()=>{setSearch("");setProtocol("All")}}>Clear</button>
      </div>
    </section>

    <section className="panel table-panel">
      <div className="panel-head">
        <div><span className="eyebrow">FLOW RECORDS</span><h2>{logs.length} matching flows</h2></div>
        <span className="table-meta">Click any row for details</span>
      </div>

      {loading ? <LoadingState text="Searching logs…" /> :
       shown.length ? <>
         <TrafficTable logs={shown} onSelect={setSelected}/>
         <div className="pagination">
           <span>Showing <b>{from}–{to}</b> of <b>{logs.length}</b></span>
           <div className="page-controls">
             <button className="page-btn" disabled={page===1} onClick={()=>setPage(p=>Math.max(1,p-1))}><ChevronLeft size={15}/> Previous</button>
             <span className="page-indicator">Page {page} / {totalPages}</span>
             <button className="page-btn" disabled={page===totalPages} onClick={()=>setPage(p=>Math.min(totalPages,p+1))}>Next <ChevronRight size={15}/></button>
           </div>
         </div>
       </> :
       <EmptyState text="No logs match the current filters."/>
      }
    </section>

    <FlowModal log={selected} onClose={()=>setSelected(null)}/>
  </div>
}