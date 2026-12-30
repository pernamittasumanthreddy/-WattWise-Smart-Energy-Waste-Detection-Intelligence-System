"""Load diversity and coincidence factor calculations."""
from __future__ import annotations


def compute_diversity_factor(individual_peaks_kw: list[float], coincident_peak_kw: float) -> dict:
    sum_peaks = sum(max(float(p), 0.0) for p in individual_peaks_kw)
    coinc = max(float(coincident_peak_kw or 0.0), 0.0)
    if sum_peaks <= 0 or coinc <= 0:
        return {"sum_individual_peaks_kw": round(sum_peaks, 2), "coincident_peak_kw": round(coinc, 2), "diversity_factor": 1.0, "coincidence_factor": 1.0}
    return {
        "sum_individual_peaks_kw": round(sum_peaks, 2),
        "coincident_peak_kw": round(coinc, 2),
        "diversity_factor": round(sum_peaks / coinc, 3),
        "coincidence_factor": round(coinc / sum_peaks, 3),
    }
