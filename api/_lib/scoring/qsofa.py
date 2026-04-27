"""qSOFA — Singer M, et al. The Third International Consensus Definitions
for Sepsis and Septic Shock (Sepsis-3). JAMA. 2016;315(8):801-810.

One point each for:
  - Respiratory rate >= 22/min
  - Systolic BP <= 100 mmHg
  - Altered mentation (GCS < 15)
A score >= 2 indicates substantially elevated mortality risk in suspected
infection.
"""
from __future__ import annotations

from typing import Any, Dict

from ..schemas import ClinicalSnapshot, ScoreResult


def score_qsofa(snap: ClinicalSnapshot) -> ScoreResult:
    contributing = []
    inputs: Dict[str, Any] = {}
    points = 0

    if snap.respiratory_rate is not None:
        inputs["respiratory_rate"] = snap.respiratory_rate
        if snap.respiratory_rate >= 22:
            points += 1
            contributing.append(f"Respiratory rate {snap.respiratory_rate} >= 22/min")

    if snap.systolic_bp is not None:
        inputs["systolic_bp"] = snap.systolic_bp
        if snap.systolic_bp <= 100:
            points += 1
            contributing.append(f"Systolic BP {snap.systolic_bp} <= 100 mmHg")

    altered = False
    if snap.glasgow_coma_scale is not None:
        inputs["glasgow_coma_scale"] = snap.glasgow_coma_scale
        if snap.glasgow_coma_scale < 15:
            altered = True
            contributing.append(f"GCS {snap.glasgow_coma_scale} < 15 (altered mentation)")
    elif snap.altered_mental_status is True:
        altered = True
        inputs["altered_mental_status"] = True
        contributing.append("Altered mental status reported")
    if altered:
        points += 1

    fired = points >= 2
    summary = (
        f"qSOFA {points}/3 — positive (>=2) in suspected infection."
        if fired
        else f"qSOFA {points}/3 — negative."
    )

    return ScoreResult(
        name="qSOFA",
        score=points,
        fired=fired,
        risk_band="positive" if fired else "negative",
        contributing=contributing,
        inputs=inputs,
        summary=summary,
    )
