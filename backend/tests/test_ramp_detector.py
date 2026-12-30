from apps.anomalies.ramp_detector import detect_ramp_spikes


def test_detect_ramp_spikes():
    events = detect_ramp_spikes([10.0, 12.0, 45.0, 44.0], max_jump_kwh=20.0)
    assert len(events) == 1
    assert events[0]["index"] == 2
    assert events[0]["delta_kwh"] == 33.0
