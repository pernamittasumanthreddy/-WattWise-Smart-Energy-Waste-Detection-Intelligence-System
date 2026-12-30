"""Energy unit conversion utilities."""
from __future__ import annotations

KWH_FACTORS = {
    "wh": 1000.0,
    "kwh": 1.0,
    "mwh": 0.001,
    "gwh": 1e-6,
    "gj": 0.0036,
    "mj": 3.6,
    "btu": 3412.142,
}


def convert_energy(value: float, from_unit: str, to_unit: str) -> float:
    fu = from_unit.strip().lower()
    tu = to_unit.strip().lower()
    if fu not in KWH_FACTORS or tu not in KWH_FACTORS:
        raise ValueError(f"Unsupported unit conversion: {from_unit} -> {to_unit}")
    kwh = float(value) / KWH_FACTORS[fu]
    return round(kwh * KWH_FACTORS[tu], 6)
