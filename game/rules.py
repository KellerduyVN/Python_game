"""Shared deterministic score rules; the backend uses these as the authority."""
from __future__ import annotations

SCORE_KEYS = ("confidentiality", "integrity", "availability", "hygiene")
WEIGHTS = {"confidentiality": .30, "integrity": .25, "availability": .20, "hygiene": .25}


def composite_score(scores: dict[str, int | float]) -> int:
    return round(sum(float(scores.get(key, 0)) * weight for key, weight in WEIGHTS.items()))


def apply_score_effects(scores: dict[str, int], effects: dict[str, int]) -> dict[str, int]:
    return {key: max(0, min(100, int(scores.get(key, 0)) + int(effects.get(key, 0))))
            for key in SCORE_KEYS}


def security_rank(score: int) -> str:
    if score >= 90:
        return "S"
    if score >= 80:
        return "A"
    if score >= 70:
        return "B"
    if score >= 55:
        return "C"
    return "D"
