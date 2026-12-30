"""Power-factor, apparent power (kVA), and reactive power (kVAR) utilities."""
from __future__ import annotations

import math


def analyze_power_factor(active_kw: float, power_factor: float, target_pf: float = 0.90) -> dict:
    kw = max(float(active_kw or 0.0), 0.0)
    pf = max(0.01, min(1.0, float(power_factor or 1.0)))
    kva = kw / pf
    kvar = math.sqrt(max(0.0, kva * kva - kw * kw))
    penalty_risk = pf < target_pf
    return {
        "active_kw": round(kw, 2),
        "power_factor": round(pf, 3),
        "apparent_kva": round(kva, 2),
        "reactive_kvar": round(kvar, 2),
        "below_target": penalty_risk,
        "target_pf": target_pf,
    }
