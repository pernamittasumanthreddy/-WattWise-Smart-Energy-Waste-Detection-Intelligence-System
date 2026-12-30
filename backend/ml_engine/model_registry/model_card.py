"""Structured Markdown ML model card builder."""
from __future__ import annotations


def render_model_card(meta: dict) -> str:
    metrics_lines = "\n".join(f"- **{k}:** `{v}`" for k, v in (meta.get("metrics") or {}).items()) or "- None recorded"
    feats = ", ".join(f"`{c}`" for c in (meta.get("feature_columns") or [])) or "None"
    return (
        f"# Model Card: {meta.get('name', 'WattWise Model')}\n\n"
        f"- **Version:** `{meta.get('version', 'unknown')}`\n"
        f"- **Task:** `{meta.get('task', 'unspecified')}`\n"
        f"- **Training Rows:** {meta.get('training_rows', 0)}\n\n"
        f"## Metrics\n{metrics_lines}\n\n"
        f"## Features\n{feats}\n\n"
        "## Limitations & Transparency\n"
        "- Anomaly indicators represent statistical diagnostic context, never causal proof.\n"
        "- Forecasts trained on synthetic dev data must not be cited as real utility commitments.\n"
    )
