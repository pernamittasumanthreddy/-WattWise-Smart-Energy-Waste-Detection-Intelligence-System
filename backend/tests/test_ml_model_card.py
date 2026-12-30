from ml_engine.model_registry.model_card import render_model_card


def test_render_model_card():
    md = render_model_card({
        "name": "Isolation Forest",
        "version": "if-v1",
        "task": "anomaly_detection",
        "metrics": {"flagged_ratio_pct": 5.5},
        "feature_columns": ["hour", "kwh"],
        "training_rows": 500,
    })
    assert "if-v1" in md
    assert "never causal proof" in md
