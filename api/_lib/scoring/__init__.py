"""Bedside scoring rules. Each module exposes a single score_* function
taking a ClinicalSnapshot and returning a ScoreResult."""
from .qsofa import score_qsofa
from .news2 import score_news2
from .be_fast import score_be_fast
from .heart import score_heart
from .wells import score_wells
from .esi import derive_esi

__all__ = [
    "score_qsofa",
    "score_news2",
    "score_be_fast",
    "score_heart",
    "score_wells",
    "derive_esi",
]
