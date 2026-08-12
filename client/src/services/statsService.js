import api from "./api";

export async function getCurrentStats() {
  const { data } = await api.get("/stats/current");
  return data;
}

export async function getTrafficStats(duration = "1h") {
  const { data } = await api.get(`/stats/traffic?duration=${duration}`);
  return data.data;
}

export async function getProtocolStats() {
  const { data } = await api.get("/stats/protocols");
  return data;
}

export async function getTopSources(limit = 10) {
  const { data } = await api.get(`/stats/top-sources?limit=${limit}`);
  return data.sources;
}