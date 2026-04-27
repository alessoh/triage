import pytest

from _lib.schemas import ClinicalSnapshot, ScoreResult
from _lib.scoring import derive_esi


def fired_score(name: str, fired: bool, risk_band: str = "") -> ScoreResult:
    return ScoreResult(name=name, score=0, fired=fired, risk_band=risk_band)


def test_esi_level_1_airway():
    snap = ClinicalSnapshot(airway_compromise=True)
    r = derive_esi(snap, {})
    assert r.score == 1


def test_esi_level_1_low_gcs():
    snap = ClinicalSnapshot(glasgow_coma_scale=7)
    r = derive_esi(snap, {})
    assert r.score == 1


def test_esi_level_2_qsofa_positive():
    snap = ClinicalSnapshot()
    fired = {"qSOFA": fired_score("qSOFA", True, "positive")}
    r = derive_esi(snap, fired)
    assert r.score == 2


def test_esi_level_2_be_fast_positive():
    snap = ClinicalSnapshot()
    fired = {"BE-FAST": fired_score("BE-FAST", True, "positive")}
    r = derive_esi(snap, fired)
    assert r.score == 2


def test_esi_level_2_news2_high():
    snap = ClinicalSnapshot()
    fired = {"NEWS2": fired_score("NEWS2", True, "high")}
    r = derive_esi(snap, fired)
    assert r.score == 2


def test_esi_level_2_severe_pain():
    snap = ClinicalSnapshot(severe_pain_score=9)
    r = derive_esi(snap, {})
    assert r.score == 2


def test_esi_level_2_danger_vitals():
    snap = ClinicalSnapshot(heart_rate=150)
    r = derive_esi(snap, {})
    assert r.score == 2


def test_esi_level_4_minor_complaint():
    snap = ClinicalSnapshot(chief_complaint="sprained ankle from soccer")
    r = derive_esi(snap, {})
    assert r.score == 4


def test_esi_level_3_default():
    snap = ClinicalSnapshot(chief_complaint="abdominal pain", heart_rate=82, systolic_bp=120)
    r = derive_esi(snap, {})
    assert r.score == 3


def test_esi_level_2_altered_mental_status():
    snap = ClinicalSnapshot(altered_mental_status=True)
    r = derive_esi(snap, {})
    assert r.score == 2
