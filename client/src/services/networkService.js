let mockStatus = {
  status: "stopped",
  interface: null,
  started_at: null
};

const MOCK = import.meta.env.VITE_USE_MOCK !== "false";

const delay = (ms = 220) => new Promise((r) => setTimeout(r, ms));

const interfaces = [
  { name: "Wi-Fi", description: "Wireless network adapter" },
  { name: "Ethernet", description: "Gigabit Ethernet adapter" },
  { name: "Loopback", description: "Local loopback interface" }
];

export async function getInterfaces() {
  if (!MOCK) {
    const { data } = await (await import("./api")).default.get("/network/interfaces");
    return data.interfaces;
  }
  await delay();
  return interfaces;
}

export async function getStatus() {
  if (!MOCK) {
    const { data } = await (await import("./api")).default.get("/network/status");
    return data;
  }
  await delay(80);
  return { ...mockStatus };
}

export async function startMonitoring(interfaceName) {
  if (!MOCK) {
    const { data } = await (await import("./api")).default.post("/network/start", { interface: interfaceName });
    return data;
  }
  await delay(350);
  mockStatus = {
    status: "running",
    interface: interfaceName,
    started_at: new Date().toISOString()
  };
  return { ...mockStatus };
}

export async function stopMonitoring() {
  if (!MOCK) {
    const { data } = await (await import("./api")).default.post("/network/stop");
    return data;
  }
  await delay(300);
  mockStatus = { status: "stopped", interface: null, started_at: null };
  return { ...mockStatus };
}