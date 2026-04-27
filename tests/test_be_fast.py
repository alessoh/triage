import pytest

from _lib.schemas import ClinicalSnapshot
from _lib.scoring import score_be_fast


@pytest.mark.parametrize(
    "snap, expected_fired",
    [
        # Slurred speech alone fires
        (ClinicalSnapshot(history=["sudden slurred speech this morning"]), True),
        # Facial droop fires
        (ClinicalSnapshot(chief_complaint="facial droop on the right"), True),
        # Arm weakness fires
        (ClinicalSnapshot(history=["arm weakness on left side since 7am"]), True),
        # Vision change fires
        (ClinicalSnapshot(history=["sudden double vision"]), True),
        # Balance disturbance fires
        (ClinicalSnapshot(history=["sudden ataxia, can't stand"]), True),
        # Focal neuro deficit fires explicitly
        (ClinicalSnapshot(focal_neuro_deficits=True), True),
        # No relevant content -> negative
        (ClinicalSnapshot(history=["mild headache, slept badly"]), False),
        # Sprained ankle -> negative
        (ClinicalSnapshot(chief_complaint="sprained ankle from soccer"), False),
        # Onset documented adds note
        (ClinicalSnapshot(history=["slurring speech"], onset_time="06:45"), True),
    ],
)
def test_be_fast(snap, expected_fired):
    r = score_be_fast(snap)
    assert r.fired is expected_fired
    assert r.name == "BE-FAST"
