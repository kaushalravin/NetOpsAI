
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd


MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "models"
    / "xgboost_ids_v3_grouped.joblib"
)

# Keys must match the exact feature names and order used in training.
FEATURE_MAP = {
    "Destination Port": "destination_port",
    "Flow Duration": "flow_duration",
    "Total Fwd Packets": "total_forward_packets",
    "Total Backward Packets": "total_backward_packets",
    "Total Length of Fwd Packets": "total_length_forward_packets",
    "Total Length of Bwd Packets": "total_length_backward_packets",
    "Fwd Packet Length Mean": "forward_packet_length_mean",
    "Bwd Packet Length Mean": "backward_packet_length_mean",
    "Flow Bytes/s": "flow_bytes_per_second",
    "Flow Packets/s": "flow_packets_per_second",
    "Flow IAT Mean": "flow_iat_mean",
    "Fwd IAT Mean": "forward_iat_mean",
    "Bwd IAT Mean": "backward_iat_mean",
    "Fwd PSH Flags": "forward_psh_flags",
    "Bwd PSH Flags": "backward_psh_flags",
    "Fwd URG Flags": "forward_urg_flags",
    "SYN Flag Count": "syn_flag_count",
    "ACK Flag Count": "ack_flag_count",
    "RST Flag Count": "rst_flag_count",
    "FIN Flag Count": "fin_flag_count",
    "Average Packet Size": "average_packet_size",
    "Active Mean": "active_mean",
    "Idle Mean": "idle_mean",
}


class IDSInference:
    def __init__(self) -> None:
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"IDS model not found: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)
        self.feature_names = list(FEATURE_MAP.keys())

        if len(self.feature_names) != 23:
            raise ValueError("Expected exactly 23 IDS features")

    def predict(self, features: dict[str, Any]) -> dict[str, Any]:
        missing = [
            name
            for name in FEATURE_MAP.values()
            if name not in features
        ]
        if missing:
            raise ValueError(f"Missing IDS features: {missing}")

        row = {
            model_name: features[live_name]
            for model_name, live_name in FEATURE_MAP.items()
        }

        frame = pd.DataFrame(
            [[row[name] for name in self.feature_names]],
            columns=self.feature_names,
        )

        frame = frame.apply(pd.to_numeric, errors="coerce")
        frame = frame.replace([np.inf, -np.inf], np.nan)
        frame = frame.mask(frame < 0, np.nan)

        # The saved Pipeline performs training-fitted median imputation.
        probabilities = self.model.predict_proba(frame)[0]
        attack_probability = float(probabilities[1])

        return {
            "prediction": (
                "ATTACK" if attack_probability >= 0.25 else "BENIGN"
            ),
            "attack_probability": attack_probability,
            "threshold": 0.25,
            "model_version": "v3_grouped",
        }


ids_inference = IDSInference()
