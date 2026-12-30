"""Password strength and entropy evaluation utilities."""
from __future__ import annotations

import math
import re

COMMON_WEAK = {"password", "12345678", "qwertyui", "wattwise", "admin123", "letmein1"}


def evaluate_password_strength(password: str) -> dict:
    pw = password or ""
    feedback: list[str] = []
    if len(pw) < 8:
        feedback.append("Use at least 8 characters.")
    has_lower = bool(re.search(r"[a-z]", pw))
    has_upper = bool(re.search(r"[A-Z]", pw))
    has_digit = bool(re.search(r"\d", pw))
    has_symbol = bool(re.search(r"[^a-zA-Z0-9]", pw))

    pool = (26 if has_lower else 0) + (26 if has_upper else 0) + (10 if has_digit else 0) + (32 if has_symbol else 0)
    entropy = round(len(pw) * math.log2(max(pool, 1)), 1) if pw else 0.0

    score = 0
    score += min(40, len(pw) * 3)
    score += sum([12 for flag in (has_lower, has_upper, has_digit, has_symbol) if flag])
    score += min(12, int(entropy // 8))

    if not has_upper:
        feedback.append("Include at least one uppercase letter.")
    if not has_digit:
        feedback.append("Include at least one number.")
    if not has_symbol:
        feedback.append("Include at least one symbol.")
    if pw.lower() in COMMON_WEAK or len(set(pw)) <= 2:
        score = min(score, 20)
        feedback.append("Avoid common or repetitive passwords.")

    score = max(0, min(100, score))
    level = "strong" if score >= 75 else "fair" if score >= 50 else "weak"
    return {
        "score": score,
        "level": level,
        "entropy_bits": entropy,
        "is_acceptable": len(pw) >= 8 and score >= 50,
        "feedback": feedback,
    }
