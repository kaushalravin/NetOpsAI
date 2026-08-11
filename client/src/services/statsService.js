const protocols = ["TCP", "UDP", "ICMP"];
const ips = ["192.168.1.25", "192.168.1.12", "192.168.1.18", "10.0.0.14", "10.0.0.21"];

const jitter = (base, pct = 0.12) => Math.max(0, Math.round(base * (1 + (Math.random() * 2 - 1) * pct)));

export async function getCurrentStats() {
  const packets = jitter(12430);
  return {
    timestamp: new Date().toISOString(),
    packets_per_second: packets,
    bytes_per_second: jitter(8240000),
    active_flows: jitter(124, 0.15),
    tcp_packets: Math.round(packets * 0.74),
    udp_packets: Math.round(packets * 0.21),
    icmp_packets: Math.round(packets * 0.05),
    unique_source_ips: jitter(85, 0.08),
    unique_destination_ips: jitter(42, 0.08)
  };
}

export async function getTrafficStats() {
  const now = Date.now();
  return Array.from({ length: 18 }, (_, i) => ({
    timestamp: new Date(now - (17 - i) * 20000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }),
    packets_per_second: jitter(8500 + i * 190, 0.18),
    bytes_per_second: jitter(5400000 + i * 90000, 0.16)
  }));
}

export async function getProtocolStats() {
  const tcp = 68 + Math.random() * 8;
  const udp = 20 + Math.random() * 5;
  const icmp = 100 - tcp - udp;
  return { TCP: +tcp.toFixed(1), UDP: +udp.toFixed(1), ICMP: +icmp.toFixed(1) };
}

export async function getTopSources() {
  return ips.slice(0, 5).map((ip, i) => ({
    ip,
    packet_count: jitter(18430 / (i + 1), 0.08),
    bytes: jitter(2458234 / (i + 1), 0.08)
  }));
}