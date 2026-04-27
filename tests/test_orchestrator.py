"""Orchestrator tests.

The deterministic tests build a ClinicalSnapshot directly and exercise
produce_packet's scoring + ESI + packet-assembly path. They run in CI
without any API key.

The integration tests run only when ANTHROPIC_API_KEY is set in the
environment; they call the live extraction agent against the synthetic
transcripts in fixtures/ and confirm that the appropriate scores fire
for each case.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from _lib.orchestrator import produce_packet
from _lib.schemas import (
    ChestPainFeatures,
    ClinicalSnapshot,
    PERiskFactors,
)


FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def transcript_text(fixture_name: str) -> str:
    data = json.loads((FIXTURES / fixture_name).read_text())
    return "\n".join(data["transcript"])


# ---------- Deterministic tests (no API call) ----------

def test_orchestrator_assembles_packet_for_sepsis_snapshot():
    snap = ClinicalSnapshot(
        chief_complaint="confusion and fever for 2 days",
        age_years=67,
        respiratory_rate=26,
        heart_rate=118,
        systolic_bp=94,
        diastolic_bp=58,
        oxygen_saturation=92,
        temperature_c=38.9,
        glasgow_coma_scale=14,
        on_supplemental_oxygen=False,
        history=["fever", "cough", "recent UTI", "altered mentation"],
        altered_mental_status=True,
    )
    packet = produce_packet("ignored", snapshot=snap, skip_differential=True)
    assert packet["scores"]["qSOFA"]["fired"] is True
    assert packet["scores"]["NEWS2"]["fired"] is True
    assert packet["esi_level"] in (1, 2)
    assert packet["packet_id"]
    assert packet["created_at"]


def test_orchestrator_assembles_packet_for_stroke_snapshot():
    snap = ClinicalSnapshot(
        chief_complaint="sudden right-sided weakness and slurred speech",
        age_years=58,
        respiratory_rate=16,
        heart_rate=88,
        systolic_bp=192,
        diastolic_bp=104,
        oxygen_saturation=97,
        temperature_c=36.8,
        glasgow_coma_scale=15,
        history=["sudden slurred speech", "right arm weakness", "double vision"],
        focal_neuro_deficits=True,
        onset_time="07:15",
    )
    packet = produce_packet("ignored", snapshot=snap, skip_differential=True)
    assert packet["scores"]["BE-FAST"]["fired"] is True
    assert packet["esi_level"] in (1, 2)


def test_orchestrator_assembles_packet_for_chest_pain_snapshot():
    snap = ClinicalSnapshot(
        chief_complaint="crushing substernal chest pain radiating to left arm",
        age_years=54,
        respiratory_rate=22,
        heart_rate=110,
        systolic_bp=156,
        diastolic_bp=98,
        oxygen_saturation=96,
        temperature_c=37.1,
        glasgow_coma_scale=15,
        severe_pain_score=8,
        history=["crushing chest pain", "smoker", "diabetes", "hypertension", "prior stent"],
        chest_pain_features=ChestPainFeatures(
            history_suspicion="highly",
            risk_factors_count=3,
            known_atherosclerosis=True,
        ),
    )
    packet = produce_packet("ignored", snapshot=snap, skip_differential=True)
    assert packet["scores"]["HEART"]["fired"] is True
    assert packet["esi_level"] in (1, 2)


def test_orchestrator_assembles_packet_for_low_acuity_snapshot():
    snap = ClinicalSnapshot(
        chief_complaint="sprained ankle from intramural soccer",
        age_years=22,
        respiratory_rate=14,
        heart_rate=72,
        systolic_bp=118,
        diastolic_bp=76,
        oxygen_saturation=99,
        temperature_c=36.8,
        glasgow_coma_scale=15,
        severe_pain_score=4,
        history=["right ankle injury", "heard a pop"],
    )
    packet = produce_packet("ignored", snapshot=snap, skip_differential=True)
    assert packet["scores"]["qSOFA"]["fired"] is False
    assert packet["scores"]["NEWS2"]["fired"] is False
    assert packet["scores"]["BE-FAST"]["fired"] is False
    assert packet["esi_level"] in (4, 5)


# ---------- Integration tests (live API) ----------

needs_api = pytest.mark.skipif(
    not os.environ.get("ANTHROPIC_API_KEY"),
    reason="ANTHROPIC_API_KEY not set; skipping live agent tests.",
)


@pytest.mark.integration
@needs_api
@pytest.mark.parametrize(
    "fixture, expected",
    [
        ("synthetic_sepsis.json", "qSOFA"),
        ("synthetic_stroke.json", "BE-FAST"),
        ("synthetic_chest_pain.json", "HEART"),
    ],
)
def test_live_extraction_fires_expected_score(fixture, expected):
    transcript = transcript_text(fixture)
    packet = produce_packet(transcript, skip_differential=True)
    score = packet["scores"].get(expected)
    assert score is not None, f"{expected} score missing from packet"
    assert score["fired"] is True, f"{expected} should fire for {fixture}; packet={packet}"


@pytest.mark.integration
@needs_api
def test_live_extraction_low_acuity_fires_nothing():
    transcript = transcript_text("synthetic_low_acuity.json")
    packet = produce_packet(transcript, skip_differential=True)
    for name in ("qSOFA", "NEWS2", "BE-FAST"):
        s = packet["scores"].get(name)
        if s is not None:
            assert s["fired"] is False, f"{name} unexpectedly fired"
    heart = packet["scores"].get("HEART")
    if heart is not None:
        assert heart["fired"] is False
