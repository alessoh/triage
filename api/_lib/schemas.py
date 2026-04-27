"""Shared dataclasses describing the clinical snapshot and scoring outputs."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ChestPainFeatures:
    """Inputs to the HEART score that the triage transcript may carry."""
    history_suspicion: Optional[str] = None  # 'slight', 'moderate', 'highly'
    ecg: Optional[str] = None  # 'normal', 'nonspecific', 'significant_st'
    risk_factors_count: Optional[int] = None
    known_atherosclerosis: Optional[bool] = None
    troponin_ratio: Optional[float] = None  # x ULN; None if not measured

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class PERiskFactors:
    """Inputs to the Wells score for pulmonary embolism."""
    clinical_signs_dvt: bool = False
    pe_most_likely_diagnosis: bool = False
    heart_rate_over_100: bool = False
    immobilization_or_surgery_4wk: bool = False
    previous_dvt_or_pe: bool = False
    hemoptysis: bool = False
    active_malignancy: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ClinicalSnapshot:
    """The structured snapshot extracted from a triage interview transcript."""
    chief_complaint: Optional[str] = None
    age_years: Optional[int] = None
    sex: Optional[str] = None  # 'male', 'female', 'other'
    respiratory_rate: Optional[int] = None
    heart_rate: Optional[int] = None
    systolic_bp: Optional[int] = None
    diastolic_bp: Optional[int] = None
    oxygen_saturation: Optional[int] = None
    temperature_c: Optional[float] = None
    glasgow_coma_scale: Optional[int] = None
    on_supplemental_oxygen: Optional[bool] = None
    history: List[str] = field(default_factory=list)
    focal_neuro_deficits: Optional[bool] = None
    chest_pain_features: Optional[ChestPainFeatures] = None
    pe_risk_factors: Optional[PERiskFactors] = None
    onset_time: Optional[str] = None  # ISO 8601 or natural-language
    severe_pain_score: Optional[int] = None  # 0-10
    altered_mental_status: Optional[bool] = None
    airway_compromise: Optional[bool] = None
    breathing_compromise: Optional[bool] = None
    circulation_compromise: Optional[bool] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ClinicalSnapshot":
        cpf = data.get("chest_pain_features")
        pe = data.get("pe_risk_factors")
        return cls(
            chief_complaint=data.get("chief_complaint"),
            age_years=data.get("age_years"),
            sex=data.get("sex"),
            respiratory_rate=data.get("respiratory_rate"),
            heart_rate=data.get("heart_rate"),
            systolic_bp=data.get("systolic_bp"),
            diastolic_bp=data.get("diastolic_bp"),
            oxygen_saturation=data.get("oxygen_saturation"),
            temperature_c=data.get("temperature_c"),
            glasgow_coma_scale=data.get("glasgow_coma_scale"),
            on_supplemental_oxygen=data.get("on_supplemental_oxygen"),
            history=data.get("history") or [],
            focal_neuro_deficits=data.get("focal_neuro_deficits"),
            chest_pain_features=ChestPainFeatures(**cpf) if cpf else None,
            pe_risk_factors=PERiskFactors(**pe) if pe else None,
            onset_time=data.get("onset_time"),
            severe_pain_score=data.get("severe_pain_score"),
            altered_mental_status=data.get("altered_mental_status"),
            airway_compromise=data.get("airway_compromise"),
            breathing_compromise=data.get("breathing_compromise"),
            circulation_compromise=data.get("circulation_compromise"),
        )


@dataclass
class ScoreResult:
    """One scoring rule's output."""
    name: str
    score: Optional[float]
    fired: bool
    risk_band: Optional[str] = None
    contributing: List[str] = field(default_factory=list)
    inputs: Dict[str, Any] = field(default_factory=dict)
    summary: str = ""
    missing_inputs: List[str] = field(default_factory=list)
    score_range: Optional[List[float]] = None  # [low, high] when partial

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DifferentialItem:
    condition: str
    rationale: str
    urgency: str  # 'immediate', 'urgent', 'consider'

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
