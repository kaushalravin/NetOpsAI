const privateIps = ["192.168.1.25", "192.168.1.12", "192.168.1.18", "10.0.0.14", "10.0.0.21"];
const destinations = ["142.250.195.14", "8.8.8.8", "1.1.1.1", "172.217.160.78", "52.85.132.24"];
const protocols = ["TCP", "TCP", "TCP", "UDP", "ICMP"];

const makeLog = (i) => {
  const protocol = protocols[i % protocols.length];
  const packetCount = 20 + Math.floor(Math.random() * 210);
  return {
    id: `${Date.now()}-${i}`,
    timestamp: new Date(Date.now() - i * 18000).toISOString(),
    interface: "Wi-Fi",
    source_ip: privateIps[i % privateIps.length],
    destination_ip: destinations[i % destinations.length],
    source_port: protocol === "ICMP" ? null : 50000 + i * 37,
    destination_port: protocol === "TCP" ? 443 : protocol === "UDP" ? 53 : null,
    protocol,
    duration_seconds: +(0.4 + Math.random() * 18).toFixed(1),
    packet_count: packetCount,
    total_bytes: packetCount * (60 + Math.floor(Math.random() * 1200)),
    packets_per_second: +(packetCount / (1 + Math.random() * 8)).toFixed(1),
    bytes_per_second: Math.floor(Math.random() * 70000 + 5000),
    tcp_flags: { syn: protocol === "TCP" ? 1 : 0, ack: protocol === "TCP" ? Math.floor(packetCount * 0.72) : 0, fin: protocol === "TCP" ? 1 : 0, rst: protocol === "TCP" && Math.random() > 0.96 ? 1 : 0 }
  };
};

let logs = Array.from({ length: 32 }, (_, i) => makeLog(i));

export async function getLogs({ protocol = "All", source_ip = "" } = {}) {
  await new Promise((r) => setTimeout(r, 120));
  if (Math.random() > 0.72) logs = [makeLog(Math.floor(Math.random() * 5)), ...logs].slice(0, 50);
  return logs.filter((x) => (protocol === "All" || x.protocol === protocol) && (!source_ip || x.source_ip.includes(source_ip)));
}

export async function getLog(id) {
  return logs.find((x) => x.id === id) || logs[0];
}