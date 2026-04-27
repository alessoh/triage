"""NEWS2 — Royal College of Physicians. National Early Warning Score
(NEWS) 2: Standardising the assessment of acute-illness severity in the
NHS. RCP, 2017.

Aggregate score with bands:
  0-4 = low, 5-6 = medium (or any single parameter scoring 3), >=7 = high.
This implementation uses Scale 1 oxygen saturation thresholds.
"""
from __future__ import annotations

from typing import Any, Dict

from ..schemas import ClinicalSnapshot, ScoreResult


def _rr_points(rr: int) -> int:
    if rr <= 8 or rr >= 25:
        return 3
    if 21 <= rr <= 24:
        return 2
    if 9 <= rr <= 11:
        return 1
    return 0


def _spo2_points(spo2: int) -> int:
    if spo2 <= 91:
        return 3
    if spo2 in (92, 93):
        return 2
    if spo2 in (94, 95):
        return 1
    return 0


def _temp_points(t: float) -> int:
    if t <= 35.0:
        return 3
    if t <= 36.0:
        return 1
    if t <= 38.0:
        return 0
    if t <= 39.0:
        return 1
    return 2


def _sbp_points(sbp: int) -> int:
    if sbp <= 90 or sbp >= 220:
        return 3
    if 91 <= sbp <= 100:
        return 2
    if 101 <= sbp <= 110:
        return 1
    return 0


def _hr_points(hr: int) -> int:
    if hr <= 40 or hr >= 131:
        return 3
    if 111 <= hr <= 130:
        return 2
    if (41 <= hr <= 50) or (91 <= hr <= 110):
        return 1
    return 0


def score_news2(snap: ClinicalSnapshot) -> ScoreResult:
    contributing = []
    inputs: Dict[str, Any] = {}
    breakdown: Dict[str, int] = {}
    total = 0
    any_three = False

    def add(name: str, value: Any, pts: int) -> None:
        nonlocal total, any_three
        breakdown[name] = pts
        total += pts
        if pts == 3:
            any_three = True
        if pts > 0:
            contributing.append(f"{name} {value} → +{pts}")

    if snap.respiratory_rate is not None:
        inputs["respiratory_rate"] = snap.respiratory_rate
        add("respiratory_rate", snap.respiratory_rate, _rr_points(snap.respiratory_rate))

    if snap.oxygen_saturation is not None:
        inputs["oxygen_saturation"] = snap.oxygen_saturation
        add("oxygen_saturation", snap.oxygen_saturation, _spo2_points(snap.oxygen_saturation))

    if snap.on_supplemental_oxygen is not None:
        inputs["on_supplemental_oxygen"] = snap.on_supplemental_oxygen
        pts = 2 if snap.on_supplemental_oxygen else 0
        add("supplemental_oxygen", snap.on_supplemental_oxygen, pts)

    if snap.temperature_c is not None:
        inputs["temperature_c"] = snap.temperature_c
        add("temperature_c", snap.temperature_c, _temp_points(snap.temperature_c))

    if snap.systolic_bp is not None:
        inputs["systolic_bp"] = snap.systolic_bp
        add("systolic_bp", snap.systolic_bp, _sbp_points(snap.systolic_bp))

    if snap.heart_rate is not None:
        inputs["heart_rate"] = snap.heart_rate
        add("heart_rate", snap.heart_rate, _hr_points(snap.heart_rate))

    if snap.glasgow_coma_scale is not None:
        inputs["glasgow_coma_scale"] = snap.glasgow_coma_scale
        pts = 3 if snap.glasgow_coma_scale < 15 else 0
        add("consciousness", snap.glasgow_coma_scale, pts)
    elif snap.altered_mental_status is True:
        inputs["altered_mental_status"] = True
        add("consciousness", "altered", 3)

    if total >= 7:
        risk_band = "high"
    elif total >= 5 or any_three:
        risk_band = "medium"
    else:
        risk_band = "low"

    fired = risk_band in ("medium", "high")
    summary = f"NEWS2 total {total} ({risk_band} risk)"
    if any_three and total < 5:
        summary += " — single-parameter score of 3 elevates band."

    result = ScoreResult(
        name="NEWS2",
        score=total,
        fired=fired,
        risk_band=risk_band,
        contributing=contributing,
        inputs=inputs,
        summary=summary,
    )
    result.inputs["breakdown"] = breakdown
    return result
