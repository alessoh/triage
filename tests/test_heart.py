import pytest

from _lib.schemas import ChestPainFeatures, ClinicalSnapshot
from _lib.scoring import score_heart


def cpf(**kw):
    return ChestPainFeatures(**kw)


@pytest.mark.parametrize(
    "age, features, expected_score, expected_fired, expected_band",
    [
        # All zero — low (no missing)
        (40, cpf(history_suspicion="slight", ecg="normal", risk_factors_count=0, troponin_ratio=0.5), 0, False, "low"),
        # Moderate history + age 65 + 3 RFs -> 1+2+2=5 plus normal ECG/trop=0 -> 5 moderate
        (65, cpf(history_suspicion="moderate", ecg="normal", risk_factors_count=3, troponin_ratio=0.5), 5, True, "moderate"),
        # Highly suspicious + significant ST + age 70 + atherosclerosis + trop > 3x -> 2+2+2+2+2=10 high
        (70, cpf(history_suspicion="highly", ecg="significant_st", risk_factors_count=0,
                 known_atherosclerosis=True, troponin_ratio=4.0), 10, True, "high"),
        # Boundary moderate at 4: H1 E1 A1 RF1 T0 -> 4
        (50, cpf(history_suspicion="moderate", ecg="nonspecific", risk_factors_count=1, troponin_ratio=0.5), 4, True, "moderate"),
        # Just under 4: H1 E0 A1 RF1 T0 -> 3
        (50, cpf(history_suspicion="moderate", ecg="normal", risk_factors_count=1, troponin_ratio=0.5), 3, False, "low"),
        # Age boundaries
        (44, cpf(history_suspicion="slight", ecg="normal", risk_factors_count=0, troponin_ratio=0), 0, False, "low"),
        (45, cpf(history_suspicion="slight", ecg="normal", risk_factors_count=0, troponin_ratio=0), 1, False, "low"),
        (64, cpf(history_suspicion="slight", ecg="normal", risk_factors_count=0, troponin_ratio=0), 1, False, "low"),
        (65, cpf(history_suspicion="slight", ecg="normal", risk_factors_count=0, troponin_ratio=0), 2, False, "low"),
    ],
)
def test_heart_complete(age, features, expected_score, expected_fired, expected_band):
    snap = ClinicalSnapshot(age_years=age, chest_pain_features=features)
    r = score_heart(snap)
    assert r.score == expected_score
    assert r.fired is expected_fired
    assert r.risk_band == expected_band
    assert r.missing_inputs == []


def test_heart_partial_inputs_marks_missing():
    # Triage scenario: only history + age known
    snap = ClinicalSnapshot(
        age_years=58,
        chest_pain_features=cpf(history_suspicion="highly"),
    )
    r = score_heart(snap)
    assert "ECG" in r.missing_inputs
    assert "Troponin" in r.missing_inputs
    assert "Risk factors" in r.missing_inputs
    # known portion: H=2, A=1 -> low_total 3, but range up to 3 + 2*3=9
    assert r.score_range[0] == 3
    assert r.score_range[1] == 9
    assert r.fired is False  # low bound below 4


def test_heart_partial_lower_bound_fires():
    # Highly suspicious + age 70 + significant ST: low bound 2+2+2 = 6 already fires
    snap = ClinicalSnapshot(
        age_years=70,
        chest_pain_features=cpf(history_suspicion="highly", ecg="significant_st"),
    )
    r = score_heart(snap)
    assert r.fired is True
    assert r.score_range[0] == 6
