import { AlertTriangle, Inbox, LoaderCircle } from "lucide-react";

export function LoadingState({ text = "Loading network data…" }) {
  return <div className="state"><LoaderCircle className="spin" size={22}/><span>{text}</span></div>;
}
export function ErrorState({ text = "Unable to connect to monitoring server.", onRetry }) {
  return <div className="state error"><AlertTriangle size={22}/><span>{text}</span>{onRetry && <button className="btn secondary" onClick={onRetry}>Retry</button>}</div>;
}
export function EmptyState({ text = "No network traffic recorded yet." }) {
  return <div className="state"><Inbox size={22}/><span>{text}</span></div>;
}