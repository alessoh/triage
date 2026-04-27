"""Emergency Severity Index (ESI) v4 — Gilboy N, et al. Emergency Severity
Index (ESI): A Triage Tool for Emergency Department Care, Version 4.
AHRQ Publication No. 12-0014. November 2011.

Five-level acuity scale:
  Level 1: Immediate life or limb threat (intubation needs, sustained
    hypotension, unresponsive). Forced by airway/breathing/circulation
    compromise.
  Level 2: High-risk situation — severe pain (>= 8/10), confused/lethargic,
    or any single vital sign in danger zone. Forced by qSOFA positive,
    BE-FAST positive, NEWS2 high.
  Level 3-5: Determined by expected resource utilization (many / one / none).

This implementation derives an ESI level from the snapshot plus the
fired-score map produced upstream.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..schemas import ClinicalSnapshot, ScoreResult


_VITAL_DANGER = {
    # (parameter, predicate-description, predicate-fn)
    "heart_rate>140": lambda s: s.heart_rate is not None and s.heart_rate > 140,
    "respiratory_rate>30": lambda s: s.respiratory_rate is not None and s.respiratory_rate > 30,
    "spo2<92": lambda s: s.oxygen_saturation is not None and s.oxygen_saturation < 92,
    "sbp<90": lambda s: s.systolic_bp is not None and s.systolic_bp < 90,
}


def derive_esi(snap: ClinicalSnapshot, fired: Dict[str, ScoreResult]) -> ScoreResult:
    contributing: List[str] = []
    inputs: Dict[str, Any] = {}

    # Level 1 — immediate life/limb threat
    level_1_reasons = []
    if snap.airway_compromise:
        level_1_reasons.append("Airway compromise")
    if snap.breathing_compromise:
        level_1_reasons.append("Severe respiratory distress")
    if snap.circulation_compromise:
        level_1_reasons.append("Circulatory failure")
    if snap.glasgow_coma_scale is not None and snap.glasgow_coma_scale <= 8:
        level_1_reasons.append(f"GCS {snap.glasgow_coma_scale} (severe depression)")

    if level_1_reasons:
        contributing.extend(level_1_reasons)
        return ScoreResult(
            name="ESI",
            score=1,
            fired=True,
            risk_band="level_1",
            contributing=contributing,
            inputs=inputs,
            summary="ESI 1 — immediate threat to life or limb.",
        )

    # Level 2 — high-risk situation, severe pain, confused/lethargic, or
    # any positive high-acuity rule
    level_2_reasons = []
    for name in ("qSOFA", "BE-FAST"):
        s = fired.get(name)
        if s and s.fired:
            level_2_reasons.append(f"{name} positive")
    news = fired.get("NEWS2")
    if news and news.risk_band == "high":
        level_2_reasons.append("NEWS2 high risk")
    heart = fired.get("HEART")
    if heart and heart.fired:
        level_2_reasons.append("HEART moderate or higher")
    wells = fired.get("Wells")
    if wells and wells.fired:
        level_2_reasons.append("Wells PE likely")
    if snap.severe_pain_score is not None and snap.severe_pain_score >= 8:
        level_2_reasons.append(f"Severe pain {snap.severe_pain_score}/10")
    if snap.altered_mental_status or (
        snap.glasgow_coma_scale is not None and snap.glasgow_coma_scale < 15
    ):
        level_2_reasons.append("Altered mental status")
    danger_vitals = [
        desc for desc, fn in _VITAL_DANGER.items() if fn(snap)
    ]
    if danger_vitals:
        level_2_reasons.append("Vital sign danger zone: " + ", ".join(danger_vitals))

    if level_2_reasons:
        contributing.extend(level_2_reasons)
        return ScoreResult(
            name="ESI",
            score=2,
            fired=True,
            risk_band="level_2",
            contributing=contributing,
            inputs=inputs,
            summary="ESI 2 — high-risk situation.",
        )

    # Levels 3-5 by expected resource burden. Without a reliable resource
    # estimator at triage, default to level 3 unless the chief complaint
    # is clearly minor.
    minor_keywords = (
        "sprain", "ankle", "stub", "abrasion", "minor cut", "scrape",
        "sore throat", "rash",
    )
    cc = (snap.chief_complaint or "").lower()
    if any(k in cc for k in minor_keywords):
        return ScoreResult(
            name="ESI",
            score=4,
            fired=False,
            risk_band="level_4",
            contributing=["Minor complaint, single-resource expected"],
            inputs=inputs,
            summary="ESI 4 — single resource expected.",
        )

    return ScoreResult(
        name="ESI",
        score=3,
        fired=False,
        risk_band="level_3",
        contributing=["Multiple resources likely; no level 1/2 criteria met"],
        inputs=inputs,
        summary="ESI 3 — multiple resources expected.",
    )
