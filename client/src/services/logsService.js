import api from "./api";

export async function getLogs({ limit = 50, skip = 0, protocol = "All", source_ip = "" } = {}) {
  const params = new URLSearchParams();
  params.append("limit", limit);
  params.append("skip", skip);
  if (protocol && protocol !== "All") params.append("protocol", protocol);
  if (source_ip) params.append("source_ip", source_ip);
  
  const { data } = await api.get(`/logs?${params.toString()}`);
  // Return just the logs array since the UI currently expects an array,
  // or return the whole data if the UI handles pagination natively.
  // The UI currently expects an array. Let's return the logs array.
  return data.logs;
}

export async function getLog(id) {
  const { data } = await api.get(`/logs/${id}`);
  return data;
}