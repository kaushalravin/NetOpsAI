import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class FeatureExtractor:
    @staticmethod
    def calculate_iat_mean(timestamps: List[float]) -> float:
        """Calculate the mean Inter-Arrival Time (IAT) of a list of timestamps."""
        if len(timestamps) < 2:
            return 0.0
        
        # Sort timestamps to ensure chronological order
        sorted_ts = sorted(timestamps)
        iats = [sorted_ts[i] - sorted_ts[i-1] for i in range(1, len(sorted_ts))]
        return float(sum(iats) / len(iats))

    @staticmethod
    def calculate_active_idle(timestamps: List[float], idle_threshold: float = 5.0) -> tuple[float, float]:
        """
        Calculate active_mean and idle_mean.
        An idle period is defined when the time difference between consecutive
        packets exceeds the idle_threshold (default 5.0 seconds).
        An active period is the time elapsed between idle periods.
        """
        if not timestamps:
            return 0.0, 0.0
        
        sorted_ts = sorted(timestamps)
        flow_duration = sorted_ts[-1] - sorted_ts[0]
        
        if len(sorted_ts) < 2:
            return float(flow_duration), 0.0

        active_periods: List[float] = []
        idle_periods: List[float] = []

        active_start = sorted_ts[0]
        prev_ts = sorted_ts[0]

        for ts in sorted_ts[1:]:
            diff = ts - prev_ts
            if diff > idle_threshold:
                # End of active period
                active_len = prev_ts - active_start
                if active_len > 0:
                    active_periods.append(active_len)
                # Idle period length
                idle_periods.append(diff)
                # Start new active period
                active_start = ts
            prev_ts = ts

        # Add the final active period
        active_len = prev_ts - active_start
        if active_len >= 0:
            active_periods.append(active_len)

        # Fallback values if lists are empty
        active_mean = sum(active_periods) / len(active_periods) if active_periods else flow_duration
        idle_mean = sum(idle_periods) / len(idle_periods) if idle_periods else 0.0

        return float(active_mean), float(idle_mean)

    def extract_features(self, flow_state: Any) -> Dict[str, Any]:
        """
        Extracts exactly the 24 ML features from a FlowState object.
        Avoids NaN and Infinity.
        """
        # Retrieve packet tracking lists
        fwd_timestamps = flow_state.fwd_timestamps
        bwd_timestamps = flow_state.bwd_timestamps
        fwd_lengths = flow_state.fwd_lengths
        bwd_lengths = flow_state.bwd_lengths
        
        all_timestamps = fwd_timestamps + bwd_timestamps
        all_lengths = fwd_lengths + bwd_lengths

        # Sort all timestamps to calculate duration
        sorted_all_ts = sorted(all_timestamps) if all_timestamps else []
        flow_duration = sorted_all_ts[-1] - sorted_all_ts[0] if len(sorted_all_ts) >= 2 else 0.0

        # Packets and lengths counts
        total_fwd_pkts = len(fwd_timestamps)
        total_bwd_pkts = len(bwd_timestamps)
        total_pkts = total_fwd_pkts + total_bwd_pkts

        total_len_fwd = sum(fwd_lengths)
        total_len_bwd = sum(bwd_lengths)
        total_len = total_len_fwd + total_len_bwd

        # Means
        fwd_len_mean = float(total_len_fwd / total_fwd_pkts) if total_fwd_pkts > 0 else 0.0
        bwd_len_mean = float(total_len_bwd / total_bwd_pkts) if total_bwd_pkts > 0 else 0.0
        avg_pkt_size = float(total_len / total_pkts) if total_pkts > 0 else 0.0

        # Rates
        flow_bytes_sec = float(total_len / flow_duration) if flow_duration > 0 else 0.0
        flow_pkts_sec = float(total_pkts / flow_duration) if flow_duration > 0 else 0.0

        # IATs
        flow_iat_mean = self.calculate_iat_mean(all_timestamps)
        fwd_iat_mean = self.calculate_iat_mean(fwd_timestamps)
        bwd_iat_mean = self.calculate_iat_mean(bwd_timestamps)

        # Active & Idle means
        active_mean, idle_mean = self.calculate_active_idle(all_timestamps)

        features = {
            "flow_duration": round(flow_duration, 4),
            "total_forward_packets": total_fwd_pkts,
            "total_backward_packets": total_bwd_pkts,
            "total_length_forward_packets": float(total_len_fwd),
            "total_length_backward_packets": float(total_len_bwd),
            "forward_packet_length_mean": round(fwd_len_mean, 2),
            "backward_packet_length_mean": round(bwd_len_mean, 2),
            "flow_bytes_per_second": round(flow_bytes_sec, 2),
            "flow_packets_per_second": round(flow_pkts_sec, 2),
            "flow_iat_mean": round(flow_iat_mean, 4),
            "forward_iat_mean": round(fwd_iat_mean, 4),
            "backward_iat_mean": round(bwd_iat_mean, 4),
            "forward_psh_flags": flow_state.fwd_psh_flags,
            "backward_psh_flags": flow_state.bwd_psh_flags,
            "forward_urg_flags": flow_state.fwd_urg_flags,
            "syn_flag_count": flow_state.syn_flag_count,
            "ack_flag_count": flow_state.ack_flag_count,
            "rst_flag_count": flow_state.rst_flag_count,
            "fin_flag_count": flow_state.fin_flag_count,
            "average_packet_size": round(avg_pkt_size, 2),
            "active_mean": round(active_mean, 4),
            "idle_mean": round(idle_mean, 4),
            "destination_port": int(flow_state.destination_port),
            "protocol": flow_state.protocol
        }
        
        return features

feature_extractor = FeatureExtractor()
