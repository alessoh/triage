"""Wells score for pulmonary embolism — Wells PS, et al. Derivation of a
simple clinical model to categorize patients probability of pulmonary
embolism. Thromb Haemost. 2000;83(3):416-420.

Points:
  Clinical signs of DVT: 3
  PE is most likely diagnosis: 3
  Heart rate > 100: 1.5
  Immobilization or surgery in past 4 weeks: 1.5
  Previous DVT or PE: 1.5
  Hemoptysis: 1
  Active malignancy: 1
Total > 4 = PE likely (fires); 0-4 = PE unlikely.
"""
from __future__ import annotations

from typing import Any, Dict

from ..schemas import ClinicalSnapshot, PERiskFactors, ScoreResult


def score_wells(snap: ClinicalSnapshot) -> ScoreResult:
    rf: PERiskFactors = snap.pe_risk_factors or PERiskFactors()
    contributing = []
    inputs: Dict[str, Any] = rf.to_dict()
    total = 0.0

    if rf.clinical_signs_dvt:
        total += 3
        contributing.append("Clinical signs of DVT (+3)")
    if rf.pe_most_likely_diagnosis:
        total += 3
        contributing.append("PE most likely diagnosis (+3)")
    hr_over_100 = rf.heart_rate_over_100 or (snap.heart_rate is not None and snap.heart_rate > 100)
    if hr_over_100:
        total += 1.5
        contributing.append("Heart rate > 100 (+1.5)")
    if rf.immobilization_or_surgery_4wk:
        total += 1.5
        contributing.append("Immobilization or surgery within 4 weeks (+1.5)")
    if rf.previous_dvt_or_pe:
        total += 1.5
        contributing.append("Previous DVT or PE (+1.5)")
    if rf.hemoptysis:
        total += 1
        contributing.append("Hemoptysis (+1)")
    if rf.active_malignancy:
        total += 1
        contributing.append("Active malignancy (+1)")

    if total > 4:
        risk_band = "PE_likely"
        fired = True
    else:
        risk_band = "PE_unlikely"
        fired = False

    summary = f"Wells {total} ({risk_band.replace('_', ' ')})"

    return ScoreResult(
        name="Wells",
        score=total,
        fired=fired,
        risk_band=risk_band,
        contributing=contributing,
        inputs=inputs,
        summary=summary,
    )
