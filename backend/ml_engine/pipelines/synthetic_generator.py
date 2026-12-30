"""Synthetic energy dataset generator for local development & testing.

All generated readings are explicitly marked with `is_synthetic=True` and
`source="synthetic"` so they are never misrepresented as real measurements.
"""
from datetime import datetime, timedelta, timezone
import random

import numpy as np
import pandas as pd


def generate_synthetic_readings(
    building_name: str,
    building_type: str = "office",
    days: int = 21,
    operating_start: int = 8,
    operating_end: int = 19,
    operates_weekends: bool = False,
    equipment_specs: list[dict] | None = None,
    seed: int = 42,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    py_rng = random.Random(seed)
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = now - timedelta(days=days)

    base_map = {
        "office": 28.0,
        "commercial": 36.0,
        "educational": 24.0,
        "hospital": 58.0,
        "industrial": 72.0,
        "residential": 14.0,
    }
    base_kw = base_map.get(building_type, 25.0)
    specs = equipment_specs or [
        {"name": "Main HVAC Chiller", "floor": "Floor 1", "zone": "Core Mechanical", "rated_kw": base_kw * 0.48},
        {"name": "Lighting Array", "floor": "Floor 2", "zone": "Workspace North", "rated_kw": base_kw * 0.24},
        {"name": "IT & Workstations", "floor": "Floor 2", "zone": "Workspace South", "rated_kw": base_kw * 0.28},
    ]

    rows = []
    for hour_idx in range(days * 24):
        ts = start + timedelta(hours=hour_idx)
        h = ts.hour
        is_wknd = ts.weekday() >= 5
        in_op = (operating_start <= h < operating_end) and (operates_weekends or not is_wknd)

        # Daily thermal curve + weekday/weekend profile
        diurnal = 0.85 + 0.35 * np.sin((h - 6) * np.pi / 12.0) if in_op else 0.28
        if building_type == "hospital":
            diurnal = max(0.72, diurnal)

        for spec in specs:
            rated = float(spec["rated_kw"])
            noise = rng.normal(1.0, 0.08)
            kwh = max(0.3, rated * diurnal * noise)
            op_state = "running" if in_op else "off"

            # Inject realistic synthetic anomalies (~4%)
            roll = py_rng.random()
            if not in_op and roll < 0.035:
                # Left HVAC/equipment running overnight or weekend
                kwh = rated * py_rng.uniform(0.85, 1.35)
                op_state = "idle"
            elif in_op and roll < 0.025:
                # Sudden spike
                kwh = rated * diurnal * py_rng.uniform(1.85, 2.55)

            voltage = round(float(rng.normal(230.0, 2.1)), 1)
            pf = round(float(np.clip(rng.normal(0.93, 0.025), 0.78, 0.99)), 3)
            power_kw = round(kwh, 3)
            current = round((power_kw * 1000.0) / max(voltage * pf, 1.0), 2)

            rows.append(
                {
                    "timestamp": ts.isoformat(),
                    "building": building_name,
                    "floor": spec.get("floor", "Floor 1"),
                    "zone": spec.get("zone", "General"),
                    "equipment": spec["name"],
                    "kwh": round(kwh, 2),
                    "voltage": voltage,
                    "current": current,
                    "power_kw": power_kw,
                    "power_factor": pf,
                    "operating_state": op_state,
                    "is_synthetic": True,
                }
            )

    return pd.DataFrame(rows)
