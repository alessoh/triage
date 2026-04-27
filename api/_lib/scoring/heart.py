"""HEART score for chest pain — Backus BE, et al. A prospective validation
of the HEART score for chest pain patients at the emergency department.
Int J Cardiol. 2013;168(3):2153-2158.

Components (0-2 each): History, ECG, Age, Risk factors, Troponin.
Bands: 0-3 low, 4-6 moderate, 7-10 high. Fires at moderate or above.

Triage rarely has all five inputs at the moment of triage. This implementation
accepts missing inputs and returns a [low, high] possible-score range plus
the list of inputs still required. It only fires when the lower bound of
the range is at or above 4.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from ..schemas import ChestPainFeatures, ClinicalSnapshot, ScoreResult


def _history_points(value: Optional[str]) -> Tuple[Optional[int], Optional[int]]:
    if value == "slight":
        return (0, 0)
    if value == "moderate":
        return (1, 1)
    if value == "highly":
        return (2, 2)
    return (None, None)


def _ecg_points(value: Optional[str]) -> Tuple[Optional[int], Optional[int]]:
    if value == "normal":
        return (0, 0)
    if value == "nonspecific":
        return (1, 1)
    if value == "significant_st":
        return (2, 2)
    return (None, None)


def _age_points(age: Optional[int]) -> Tuple[Optional[int], Optional[int]]:
    if age is None:
        return (None, None)
    if age < 45:
        return (0, 0)
    if age < 65:
        return (1, 1)
    return (2, 2)


def _risk_points(count: Optional[int], known: Optional[bool]) -> Tuple[Optional[int], Optional[int]]:
    if known:
        return (2, 2)
    if count is None:
        return (None, None)
    if count == 0:
        return (0, 0)
    if count <= 2:
        return (1, 1)
    return (2, 2)


def _trop_points(ratio: Optional[float]) -> Tuple[Optional[int], Optional[int]]:
    if ratio is None:
        return (None, None)
    if ratio <= 1.0:
        return (0, 0)
    if ratio <= 3.0:
        return (1, 1)
    return (2, 2)


def score_heart(snap: ClinicalSnapshot) -> ScoreResult:
    cpf: ChestPainFeatures = snap.chest_pain_features or ChestPainFeatures()
    contributing: List[str] = []
    missing: List[str] = []
    inputs: Dict[str, Any] = {
        "age_years": snap.age_years,
        "chest_pain_features": cpf.to_dict(),
    }

    components = [
        ("History", _history_points(cpf.history_suspicion)),
        ("ECG", _ecg_points(cpf.ecg)),
        ("Age", _age_points(snap.age_years)),
        ("Risk factors", _risk_points(cpf.risk_factors_count, cpf.known_atherosclerosis)),
        ("Troponin", _trop_points(cpf.troponin_ratio)),
    ]

    low_total = 0
    high_total = 0
    known_total = 0
    for name, (lo, hi) in components:
        if lo is None:
            missing.append(name)
            high_total += 2  # unknown could max out the component
        else:
            known_total += lo
            low_total += lo
            high_total += hi
            if lo > 0:
                contributing.append(f"{name}: +{lo}")

    risk_band: Optional[str]
    if low_total >= 7:
        risk_band = "high"
    elif low_total >= 4:
        risk_band = "moderate"
    elif high_total <= 3:
        risk_band = "low"
    else:
        risk_band = "indeterminate"

    fired = low_total >= 4
    if missing:
        summary = (
            f"HEART partial: known={known_total} (range {low_total}-{high_total}); "
            f"missing {', '.join(missing)}."
        )
    else:
        summary = f"HEART {low_total} ({risk_band})"

    return ScoreResult(
        name="HEART",
        score=low_total if not missing else None,
        fired=fired,
        risk_band=risk_band,
        contributing=contributing,
        inputs=inputs,
        summary=summary,
        missing_inputs=missing,
        score_range=[low_total, high_total],
    )
