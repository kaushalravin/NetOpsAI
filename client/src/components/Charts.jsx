import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, PieChart, Pie, Cell, BarChart, Bar } from "recharts";
import { formatBytes } from "../utils/format";

const tip = { background: "#1a222e", border: "1px solid #2a3544", borderRadius: 8, color: "#e8edf2" };
export function TrafficChart({ data }) {
  return <ResponsiveContainer width="100%" height={280}><LineChart data={data}><CartesianGrid stroke="#232d3b" strokeDasharray="3 4"/><XAxis dataKey="timestamp" tick={{ fill:"#7c8899", fontSize:11 }} axisLine={false} tickLine={false}/><YAxis tick={{ fill:"#7c8899", fontSize:11 }} axisLine={false} tickLine={false} tickFormatter={(v)=>`${Math.round(v/1000)}k`}/><Tooltip contentStyle={tip}/><Line type="monotone" dataKey="packets_per_second" stroke="#3dd9c4" strokeWidth={2} dot={false} activeDot={{r:4}}/></LineChart></ResponsiveContainer>;
}
export const PROTOCOL_COLORS = {
  TCP: "#3dd9c4",
  UDP: "#f0a860",
  ICMP: "#7c8899",
  ARP: "#e26d5c",
  IPV6: "#b584eb",
  DEFAULT: "#9ba6b6"
};

export const getProtocolColor = (protocol, index) => {
  const key = protocol.toUpperCase();
  if (PROTOCOL_COLORS[key]) return PROTOCOL_COLORS[key];
  const fallback = ["#9ba6b6", "#aeb9c5", "#cbd4de", "#8793a2", "#657286"];
  return fallback[index % fallback.length];
};

export function ProtocolChart({ data }) {
  const rows = Object.entries(data).map(([name,value])=>({name,value}));
  return <ResponsiveContainer width="100%" height={250}><PieChart><Pie data={rows} dataKey="value" nameKey="name" innerRadius={65} outerRadius={92} paddingAngle={3}>{rows.map((x,i)=><Cell key={x.name} fill={getProtocolColor(x.name, i)}/>)}</Pie><Tooltip contentStyle={tip}/></PieChart></ResponsiveContainer>;
}
export function TopSources({ data }) {
  const rows = data.map(x=>({...x,label:x.ip}));
  return <ResponsiveContainer width="100%" height={250}><BarChart data={rows} layout="vertical" margin={{left:10,right:10}}><CartesianGrid stroke="#232d3b" horizontal={false}/><XAxis type="number" hide/><YAxis type="category" dataKey="label" width={95} tick={{fill:"#aab4c1",fontSize:11,fontFamily:"JetBrains Mono"}} axisLine={false} tickLine={false}/><Tooltip contentStyle={tip}/><Bar dataKey="packet_count" fill="#3dd9c4" radius={[0,4,4,0]} barSize={14}/></BarChart></ResponsiveContainer>;
}