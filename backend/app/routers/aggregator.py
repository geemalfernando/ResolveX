"""Debug/dev endpoint to run the Fairness Aggregator directly against a case + check results,
without going through the full /cases pipeline. Useful for prompt-tuning the Gemini call.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ..aggregator.aggregator import run_aggregator
from ..auth import require_roles
from ..models import AggregatorInput, Verdict

router = APIRouter(prefix="/aggregator", tags=["aggregator"], dependencies=[Depends(require_roles("ops", "admin"))])


@router.post("/run", response_model=Verdict)
def run(payload: AggregatorInput) -> Verdict:
    return run_aggregator(payload)
