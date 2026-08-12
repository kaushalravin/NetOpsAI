import api from "./api";

export async function getInterfaces() {
  const { data } = await api.get("/network/interfaces");
  return data.interfaces;
}

export async function getStatus() {
  const { data } = await api.get("/network/status");
  return data;
}

export async function startMonitoring(interfaceName) {
  const { data } = await api.post("/network/start", { interface: interfaceName });
  return data;
}

export async function stopMonitoring() {
  const { data } = await api.post("/network/stop");
  return data;
}