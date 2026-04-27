"""Agent prompt templates and tool input schemas.

The system frame is the same for both agents: the model is producing inputs
to a deterministic clinical decision support system, never making the
clinical decision itself. The downstream UI refuses to display any
recommendation that has not been validated by at least one bedside scoring
rule firing.
"""
from __future__ import annotations

SAFETY_FRAME = (
    "You are an extraction component inside Triage, a clinical decision "
    "support tool used by emergency department triage nurses. You are NOT "
    "making clinical decisions. Your output is structured input to a "
    "deterministic scoring engine (qSOFA, NEWS2, BE-FAST, HEART, Wells) "
    "and to an audit log. Triage's UI refuses to show any acuity "
    "recommendation that has not been validated by at least one bedside "
    "scoring rule firing on the data you produce. The nurse retains full "
    "clinical authority. Be conservative: when a fact is not stated in "
    "the transcript, return null rather than guess."
)


EXTRACTION_PROMPT = SAFETY_FRAME + (
    "\n\nYou will receive a triage interview transcript with diarization "
    "labels (Speaker A is the nurse, Speaker B is the patient or family "
    "member, additional speakers possible). The transcript may contain "
    "hesitations, partial answers, conversational repair, and informal "
    "phrasing.\n\n"
    "Extract a ClinicalSnapshot using the provided tool. RULES:\n"
    "1. Fields not stated in the transcript MUST be null. Do not guess.\n"
    "2. Vital signs are populated only when explicitly stated by the "
    "nurse as a measurement (e.g. \"blood pressure is 92 over 58\", "
    "\"heart rate is 118\"). Never infer vitals from patient affect, "
    "skin color, or descriptions like 'looks pale'.\n"
    "3. Chief complaint is the patient's stated reason for visit, "
    "in their own words to the extent possible, NOT a diagnostic "
    "interpretation.\n"
    "4. The history field is a list of short, factual phrases drawn "
    "from the transcript (e.g. 'fever for two days', 'sudden slurred "
    "speech this morning', 'recent leg surgery').\n"
    "5. severe_pain_score is a 0-10 numeric pain rating only when the "
    "patient gives one. Do not estimate from patient demeanor.\n"
    "6. focal_neuro_deficits is true only if a clear focal deficit "
    "(unilateral weakness, facial droop, aphasia, vision loss) is "
    "stated.\n"
    "7. airway_compromise / breathing_compromise / circulation_compromise "
    "are true only when the nurse describes severe ABC instability "
    "(stridor, gasping, agonal, sustained hypotension despite fluids, "
    "imminent intubation). Do not flag for moderately abnormal vitals; "
    "those are captured in the vital sign fields.\n"
    "8. For chest pain presentations, populate chest_pain_features when "
    "the relevant inputs are stated; leave individual sub-fields null "
    "if the input is not yet known at triage (e.g. troponin usually "
    "is not back yet).\n"
    "9. For suspected PE, populate pe_risk_factors based on stated "
    "history (recent surgery, prior DVT, hemoptysis, malignancy)."
)


DIFFERENTIAL_PROMPT = SAFETY_FRAME + (
    "\n\nYou will receive a structured ClinicalSnapshot already extracted "
    "from a triage interview. Propose the top 3 to 5 high-acuity "
    "differentials worth ruling out, ranked by clinical urgency.\n\n"
    "RULES:\n"
    "1. The differential is INFORMATIONAL. The system's recommended ESI "
    "level comes from the deterministic scoring layer, not from your "
    "list. Your job is to flag conditions that the receiving physician "
    "should consciously rule in or rule out.\n"
    "2. Each entry is { condition, rationale, urgency }. urgency is "
    "exactly one of 'immediate', 'urgent', or 'consider'.\n"
    "3. Rationales must cite specific elements of the snapshot "
    "(e.g. 'RR 26 + SBP 88 + altered mentation in suspected infection') "
    "rather than generic prose.\n"
    "4. Do NOT recommend treatments, doses, or disposition. Diagnoses "
    "and rule-out priorities only.\n"
    "5. If the snapshot is too sparse to support a meaningful "
    "differential, return a single 'consider' entry that names what "
    "additional information is needed."
)


CLINICAL_SNAPSHOT_SCHEMA = {
    "type": "object",
    "properties": {
        "chief_complaint": {"type": ["string", "null"]},
        "age_years": {"type": ["integer", "null"]},
        "sex": {"type": ["string", "null"], "enum": ["male", "female", "other", None]},
        "respiratory_rate": {"type": ["integer", "null"]},
        "heart_rate": {"type": ["integer", "null"]},
        "systolic_bp": {"type": ["integer", "null"]},
        "diastolic_bp": {"type": ["integer", "null"]},
        "oxygen_saturation": {"type": ["integer", "null"]},
        "temperature_c": {"type": ["number", "null"]},
        "glasgow_coma_scale": {"type": ["integer", "null"]},
        "on_supplemental_oxygen": {"type": ["boolean", "null"]},
        "history": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Short factual phrases drawn from the transcript.",
        },
        "focal_neuro_deficits": {"type": ["boolean", "null"]},
        "chest_pain_features": {
            "type": ["object", "null"],
            "properties": {
                "history_suspicion": {
                    "type": ["string", "null"],
                    "enum": ["slight", "moderate", "highly", None],
                },
                "ecg": {
                    "type": ["string", "null"],
                    "enum": ["normal", "nonspecific", "significant_st", None],
                },
                "risk_factors_count": {"type": ["integer", "null"]},
                "known_atherosclerosis": {"type": ["boolean", "null"]},
                "troponin_ratio": {"type": ["number", "null"]},
            },
        },
        "pe_risk_factors": {
            "type": ["object", "null"],
            "properties": {
                "clinical_signs_dvt": {"type": "boolean"},
                "pe_most_likely_diagnosis": {"type": "boolean"},
                "heart_rate_over_100": {"type": "boolean"},
                "immobilization_or_surgery_4wk": {"type": "boolean"},
                "previous_dvt_or_pe": {"type": "boolean"},
                "hemoptysis": {"type": "boolean"},
                "active_malignancy": {"type": "boolean"},
            },
        },
        "onset_time": {"type": ["string", "null"]},
        "severe_pain_score": {"type": ["integer", "null"]},
        "altered_mental_status": {"type": ["boolean", "null"]},
        "airway_compromise": {"type": ["boolean", "null"]},
        "breathing_compromise": {"type": ["boolean", "null"]},
        "circulation_compromise": {"type": ["boolean", "null"]},
    },
    "required": ["chief_complaint", "history"],
}


DIFFERENTIAL_SCHEMA = {
    "type": "object",
    "properties": {
        "differentials": {
            "type": "array",
            "minItems": 1,
            "maxItems": 5,
            "items": {
                "type": "object",
                "properties": {
                    "condition": {"type": "string"},
                    "rationale": {"type": "string"},
                    "urgency": {
                        "type": "string",
                        "enum": ["immediate", "urgent", "consider"],
                    },
                },
                "required": ["condition", "rationale", "urgency"],
            },
        }
    },
    "required": ["differentials"],
}
