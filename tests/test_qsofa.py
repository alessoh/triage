import pytest

from _lib.schemas import ClinicalSnapshot
from _lib.scoring import score_qsofa


@pytest.mark.parametrize(
    "snap, expected_score, expected_fired",
    [
        # All three criteria positive
        (ClinicalSnapshot(respiratory_rate=28, systolic_bp=88, glasgow_coma_scale=13), 3, True),
        # RR + SBP only
        (ClinicalSnapshot(respiratory_rate=24, systolic_bp=98, glasgow_coma_scale=15), 2, True),
        # RR exactly 22 — boundary (counts)
        (ClinicalSnapshot(respiratory_rate=22, systolic_bp=120, glasgow_coma_scale=15), 1, False),
        # RR 21 — boundary (does not count)
        (ClinicalSnapshot(respiratory_rate=21, systolic_bp=120, glasgow_coma_scale=15), 0, False),
        # SBP exactly 100 — boundary (counts)
        (ClinicalSnapshot(respiratory_rate=18, systolic_bp=100, glasgow_coma_scale=15), 1, False),
        # SBP 101 — boundary (does not count)
        (ClinicalSnapshot(respiratory_rate=18, systolic_bp=101, glasgow_coma_scale=15), 0, False),
        # GCS 14 — altered counts
        (ClinicalSnapshot(respiratory_rate=18, systolic_bp=120, glasgow_coma_scale=14), 1, False),
        # GCS 15 — not altered
        (ClinicalSnapshot(respiratory_rate=24, systolic_bp=120, glasgow_coma_scale=15), 1, False),
        # Two criteria, fires (RR + GCS)
        (ClinicalSnapshot(respiratory_rate=24, systolic_bp=120, glasgow_coma_scale=14), 2, True),
        # Altered mental status flag without GCS — counts
        (ClinicalSnapshot(respiratory_rate=22, systolic_bp=98, altered_mental_status=True), 3, True),
    ],
)
def test_qsofa(snap, expected_score, expected_fired):
    result = score_qsofa(snap)
    assert result.score == expected_score
    assert result.fired is expected_fired
    assert result.name == "qSOFA"
