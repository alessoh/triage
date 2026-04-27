"""End-to-end pipeline: transcript -> snapshot -> scores + differential -> packet."""
from __future__ import annotations

import concurrent.futures
import datetime as _dt
import secrets
from typing import Any, Dict, List, Optional

from .claude import ClaudeClient
from .prompts import (
    CLINICAL_SNAPSHOT_SCHEMA,
    DIFFERENTIAL_PROMPT,
    DIFFERENTIAL_SCHEMA,
    EXTRACTION_PROMPT,
)
from .schemas import ClinicalSnapshot, DifferentialItem, ScoreResult
from .scoring import (
    derive_esi,
    score_be_fast,
    score_heart,
    score_news2,
    score_qsofa,
    score_wells,
)


def _run_scoring(snap: ClinicalSnapshot) -> Dict[str, ScoreResult]:
    results: Dict[str, ScoreResult] = {
        "qSOFA": score_qsofa(snap),
        "NEWS2": score_news2(snap),
        "BE-FAST": score_be_fast(snap),
        "Wells": score_wells(snap),
    }
    if snap.chest_pain_features is not None or (
        snap.chief_complaint and "chest" in snap.chief_complaint.lower()
    ):
        results["HEART"] = score_heart(snap)
    return results


def extract_snapshot(transcript: str, client: Optional[ClaudeClient] = None) -> ClinicalSnapshot:
    client = client or ClaudeClient()
    payload = client.call_with_tool(
        system=EXTRACTION_PROMPT,
        user_message=f"<transcript>\n{transcript}\n</transcript>",
        tool_name="record_clinical_snapshot",
        tool_description="Record the structured clinical snapshot extracted from the triage interview.",
        input_schema=CLINICAL_SNAPSHOT_SCHEMA,
    )
    return ClinicalSnapshot.from_dict(payload)


def propose_differential(
    snap: ClinicalSnapshot, client: Optional[ClaudeClient] = None
) -> List[DifferentialItem]:
    client = client or ClaudeClient()
    snap_text = _snapshot_for_prompt(snap)
    payload = client.call_with_tool(
        system=DIFFERENTIAL_PROMPT,
        user_message=f"<clinical_snapshot>\n{snap_text}\n</clinical_snapshot>",
        tool_name="record_differential",
        tool_description="Record the ranked clinical differential.",
        input_schema=DIFFERENTIAL_SCHEMA,
    )
    items = []
    for entry in payload.get("differentials", []):
        items.append(
            DifferentialItem(
                condition=entry["condition"],
                rationale=entry["rationale"],
                urgency=entry["urgency"],
            )
        )
    return items


def _snapshot_for_prompt(snap: ClinicalSnapshot) -> str:
    import json as _json

    return _json.dumps(snap.to_dict(), indent=2, default=str)


def produce_packet(
    transcript: str,
    client: Optional[ClaudeClient] = None,
    snapshot: Optional[ClinicalSnapshot] = None,
    skip_differential: bool = False,
) -> Dict[str, Any]:
    """Orchestrate the full triage pipeline.

    `snapshot` and `skip_differential` are integration-test hooks; production
    callers pass only the transcript.
    """
    client = client or ClaudeClient()

    if snapshot is None:
        snap = extract_snapshot(transcript, client=client)
    else:
        snap = snapshot

    if skip_differential:
        scores = _run_scoring(snap)
        differential: List[DifferentialItem] = []
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
            score_future = ex.submit(_run_scoring, snap)
            diff_future = ex.submit(propose_differential, snap, client)
            scores = score_future.result()
            try:
                differential = diff_future.result()
            except Exception:
                differential = []

    esi = derive_esi(snap, scores)
    scores["ESI"] = esi

    packet_id = secrets.token_urlsafe(9)  # 12 chars
    return {
        "packet_id": packet_id,
        "created_at": _dt.datetime.now(_dt.timezone.utc).isoformat(),
        "snapshot": snap.to_dict(),
        "scores": {k: v.to_dict() for k, v in scores.items()},
        "differential": [d.to_dict() for d in differential],
        "esi_level": esi.score,
        "esi_summary": esi.summary,
    }
