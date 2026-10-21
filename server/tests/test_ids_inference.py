
import numpy as np
import pytest

from app.services.ids_inference import ids_inference, FEATURE_MAP


@pytest.fixture
def valid_features():
    """A complete, plausible feature dictionary for an inference smoke test."""
    return {
        "destination_port": 443,
        "flow_duration": 2.0,
        "total_forward_packets": 12,
        "total_backward_packets": 10,
        "total_length_forward_packets": 1200,
        "total_length_backward_packets": 8000,
        "forward_packet_length_mean": 100.0,
        "backward_packet_length_mean": 800.0,
        "flow_bytes_per_second": 4600.0,
        "flow_packets_per_second": 11.0,
        "flow_iat_mean": 0.1,
        "forward_iat_mean": 0.15,
        "backward_iat_mean": 0.12,
        "forward_psh_flags": 2,
        "backward_psh_flags": 1,
        "forward_urg_flags": 0,
        "syn_flag_count": 1,
        "ack_flag_count": 20,
        "rst_flag_count": 0,
        "fin_flag_count": 0,
        "average_packet_size": 418.18,
        "active_mean": 1.0,
        "idle_mean": 0.0,
    }


def test_model_pipeline_loaded():
    assert ids_inference.model is not None
    assert len(ids_inference.feature_names) == 23


def test_valid_input_returns_prediction(valid_features):
    result = ids_inference.predict(valid_features)

    assert result["prediction"] in {"ATTACK", "BENIGN"}
    assert 0.0 <= result["attack_probability"] <= 1.0
    assert result["threshold"] == 0.25
    assert result["model_version"] == "v3_grouped"


def test_missing_feature_raises_clear_error(valid_features):
    valid_features.pop("destination_port")

    with pytest.raises(ValueError, match="Missing IDS features"):
        ids_inference.predict(valid_features)


def test_non_numeric_feature_is_handled_by_pipeline(valid_features):
    # Current adapter converts unparseable values to NaN;
    # the saved pipeline then applies its training-fitted imputer.
    valid_features["flow_iat_mean"] = "not-a-number"

    result = ids_inference.predict(valid_features)

    assert result["prediction"] in {"ATTACK", "BENIGN"}
    assert np.isfinite(result["attack_probability"])


def test_infinite_feature_is_handled_by_pipeline(valid_features):
    valid_features["flow_bytes_per_second"] = float("inf")

    result = ids_inference.predict(valid_features)

    assert result["prediction"] in {"ATTACK", "BENIGN"}
    assert np.isfinite(result["attack_probability"])


def test_negative_feature_is_handled_by_pipeline(valid_features):
    valid_features["flow_duration"] = -1.0

    result = ids_inference.predict(valid_features)

    assert result["prediction"] in {"ATTACK", "BENIGN"}
    assert np.isfinite(result["attack_probability"])


def test_feature_mapping_contains_all_required_live_fields():
    assert len(FEATURE_MAP) == 23
    assert len(set(FEATURE_MAP.values())) == 23
