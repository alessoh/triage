import pytest

from _lib.schemas import ClinicalSnapshot, PERiskFactors
from _lib.scoring import score_wells


def rf(**kw):
    return PERiskFactors(**kw)


@pytest.mark.parametrize(
    "snap, expected_score, expected_fired",
    [
        # All criteria absent
        (ClinicalSnapshot(pe_risk_factors=rf()), 0.0, False),
        # PE most likely + tachycardia by HR field -> 4.5 (still <=4? 4.5 > 4 fires)
        (ClinicalSnapshot(heart_rate=110, pe_risk_factors=rf(pe_most_likely_diagnosis=True)), 4.5, True),
        # DVT signs alone (3) -> unlikely
        (ClinicalSnapshot(pe_risk_factors=rf(clinical_signs_dvt=True)), 3.0, False),
        # DVT signs + previous PE (1.5) -> 4.5 likely
        (ClinicalSnapshot(pe_risk_factors=rf(clinical_signs_dvt=True, previous_dvt_or_pe=True)), 4.5, True),
        # Hemoptysis + malignancy + immobilization (1+1+1.5) -> 3.5 unlikely
        (ClinicalSnapshot(pe_risk_factors=rf(hemoptysis=True, active_malignancy=True,
                                              immobilization_or_surgery_4wk=True)), 3.5, False),
        # All criteria present -> 12.5 likely
        (ClinicalSnapshot(heart_rate=120, pe_risk_factors=rf(
            clinical_signs_dvt=True, pe_most_likely_diagnosis=True, heart_rate_over_100=True,
            immobilization_or_surgery_4wk=True, previous_dvt_or_pe=True, hemoptysis=True,
            active_malignancy=True)), 12.5, True),
        # HR exactly 100 — does NOT count
        (ClinicalSnapshot(heart_rate=100, pe_risk_factors=rf(pe_most_likely_diagnosis=True)), 3.0, False),
        # HR explicit boolean
        (ClinicalSnapshot(pe_risk_factors=rf(heart_rate_over_100=True, pe_most_likely_diagnosis=True)), 4.5, True),
        # Boundary at 4 (DVT + hemoptysis = 4.0) — NOT > 4 -> unlikely
        (ClinicalSnapshot(pe_risk_factors=rf(clinical_signs_dvt=True, hemoptysis=True)), 4.0, False),
    ],
)
def test_wells(snap, expected_score, expected_fired):
    r = score_wells(snap)
    assert r.score == expected_score, r.contributing
    assert r.fired is expected_fired
