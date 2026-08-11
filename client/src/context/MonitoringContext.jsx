import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { getInterfaces, getStatus, startMonitoring, stopMonitoring } from "../services/networkService";

const MonitoringContext = createContext(null);

export function MonitoringProvider({ children }) {
  const [status, setStatus] = useState("stopped");
  const [interfaceName, setInterfaceName] = useState(null);
  const [startedAt, setStartedAt] = useState(null);
  const [interfaces, setInterfaces] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getInterfaces().then(setInterfaces);
    getStatus().then((s) => {
      setStatus(s.status);
      setInterfaceName(s.interface);
      setStartedAt(s.started_at);
    });
  }, []);

  useEffect(() => {
    if (status !== "running") return;
    const id = setInterval(async () => {
      const s = await getStatus();
      setStatus(s.status);
      setInterfaceName(s.interface);
      setStartedAt(s.started_at);
    }, 4000);
    return () => clearInterval(id);
  }, [status]);

  const start = async (name) => {
    setLoading(true);
    const s = await startMonitoring(name);
    setStatus(s.status);
    setInterfaceName(s.interface);
    setStartedAt(s.started_at);
    setLoading(false);
  };

  const stop = async () => {
    setLoading(true);
    const s = await stopMonitoring();
    setStatus(s.status);
    setInterfaceName(null);
    setStartedAt(null);
    setLoading(false);
  };

  const value = useMemo(() => ({
    status, interfaceName, startedAt, interfaces, loading, start, stop
  }), [status, interfaceName, startedAt, interfaces, loading]);

  return <MonitoringContext.Provider value={value}>{children}</MonitoringContext.Provider>;
}

export const useMonitoring = () => useContext(MonitoringContext);