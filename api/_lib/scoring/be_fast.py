"""BE-FAST stroke screen — Aroor S, et al. Stroke. 2017;48:479-481
(extension of FAST adding Balance and Eyes).

Fires if any of: sudden balance disturbance, sudden visual disturbance,
facial droop, arm weakness/drift, speech difficulty, or any focal
neurological deficit. Onset time should be recorded when available because
it gates eligibility for time-sensitive therapies.
"""
from __future__ import annotations

from typing import Any, Dict

from ..schemas import ClinicalSnapshot, ScoreResult

_BE_FAST_KEYWORDS = {
    "balance": ["balance", "dizzy", "ataxia", "unsteady", "vertigo"],
    "eyes": ["vision", "visual", "diplopia", "double vision", "blurred vision", "blind"],
    "face": ["facial droop", "face droop", "facial weakness", "drooping"],
    "arm": ["arm weakness", "arm drift", "weakness in arm", "arm numb", "side weakness", "hemiparesis"],
    "speech": ["slurred", "slurring", "aphasia", "trouble speaking", "speech difficulty", "garbled"],
}


def score_be_fast(snap: ClinicalSnapshot) -> ScoreResult:
    contributing = []
    inputs: Dict[str, Any] = {
        "history": list(snap.history),
        "focal_neuro_deficits": snap.focal_neuro_deficits,
        "onset_time": snap.onset_time,
        "chief_complaint": snap.chief_complaint,
    }

    haystack = " ".join(snap.history or []).lower()
    if snap.chief_complaint:
        haystack += " " + snap.chief_complaint.lower()

    matched = []
    for letter, keywords in _BE_FAST_KEYWORDS.items():
        for kw in keywords:
            if kw in haystack:
                matched.append(letter)
                contributing.append(f"{letter.upper()}: matched '{kw}'")
                break

    if snap.focal_neuro_deficits:
        contributing.append("Focal neurological deficit reported")
        matched.append("focal")

    fired = len(matched) > 0

    if fired and snap.onset_time:
        contributing.append(f"Onset documented: {snap.onset_time}")
    elif fired:
        contributing.append("Onset time NOT documented — capture for tPA eligibility")

    summary = (
        f"BE-FAST positive ({', '.join(sorted(set(matched)))}) — possible stroke."
        if fired
        else "BE-FAST negative."
    )

    return ScoreResult(
        name="BE-FAST",
        score=len(set(matched)),
        fired=fired,
        risk_band="positive" if fired else "negative",
        contributing=contributing,
        inputs=inputs,
        summary=summary,
    )
