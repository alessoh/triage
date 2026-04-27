import pytest

from _lib.schemas import ClinicalSnapshot
from _lib.scoring import score_news2


def snap(**kw):
    return ClinicalSnapshot(**kw)


@pytest.mark.parametrize(
    "kwargs, expected_total, expected_band",
    [
        # All normal — score 0, low
        (dict(respiratory_rate=16, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=37.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 0, "low"),
        # RR boundary 12 -> 0; RR 11 -> 1
        (dict(respiratory_rate=12, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=37.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 0, "low"),
        (dict(respiratory_rate=11, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=37.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 1, "low"),
        # RR 25 -> 3 (single 3 -> medium)
        (dict(respiratory_rate=25, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=37.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 3, "medium"),
        # SpO2 91 -> 3, on O2 -> 2 (total 5 -> medium)
        (dict(respiratory_rate=16, oxygen_saturation=91, on_supplemental_oxygen=True,
              temperature_c=37.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 5, "medium"),
        # Septic-pattern: RR 26 (3) + SpO2 92 (2) + O2 (2) + Temp 39.5 (2) + SBP 88 (3) + HR 122 (2) + GCS 14 (3) = 17 -> high
        (dict(respiratory_rate=26, oxygen_saturation=92, on_supplemental_oxygen=True,
              temperature_c=39.5, systolic_bp=88, heart_rate=122, glasgow_coma_scale=14), 17, "high"),
        # Hypothermia 35.0 -> 3 alone -> medium
        (dict(respiratory_rate=16, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=35.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 3, "medium"),
        # SBP 110 -> 1; HR 50 -> 1 (total 2 -> low)
        (dict(respiratory_rate=16, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=37.0, systolic_bp=110, heart_rate=50, glasgow_coma_scale=15), 2, "low"),
        # Multi-points medium boundary 5 -> medium
        (dict(respiratory_rate=21, oxygen_saturation=94, on_supplemental_oxygen=True,
              temperature_c=37.0, systolic_bp=120, heart_rate=72, glasgow_coma_scale=15), 5, "medium"),
        # HR 131 -> 3, alone -> medium (single-3 escalation)
        (dict(respiratory_rate=16, oxygen_saturation=98, on_supplemental_oxygen=False,
              temperature_c=37.0, systolic_bp=120, heart_rate=131, glasgow_coma_scale=15), 3, "medium"),
    ],
)
def test_news2(kwargs, expected_total, expected_band):
    r = score_news2(snap(**kwargs))
    assert r.score == expected_total, r.contributing
    assert r.risk_band == expected_band
    assert r.fired == (expected_band in ("medium", "high"))
