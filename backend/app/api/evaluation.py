"""Evaluation API endpoints."""

import json

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import joinedload

from app.api.deps import AdminUser, DbSession
from app.evaluation.runner import EvaluationRunner
from app.models.evaluation import EvaluationRun
from app.schemas.evaluation import (
    EvaluationComparisonRow,
    EvaluationRunOut,
    EvaluationRunRequest,
)

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])


@router.post("/run", response_model=EvaluationRunOut)
def run_evaluation(
    payload: EvaluationRunRequest,
    db: DbSession,
    current_user: AdminUser,
) -> EvaluationRunOut:
    config = {
        "chunk_size": payload.chunk_size,
        "chunk_overlap": payload.chunk_overlap,
        "top_k": payload.top_k,
        "similarity_threshold": payload.similarity_threshold,
        "prompt_version": payload.prompt_version,
    }
    # Remove nulls so defaults remain authoritative when omitted.
    config = {k: v for k, v in config.items() if v is not None}

    runner = EvaluationRunner(db, current_user)
    run = runner.run(run_name=payload.run_name, config=config, limit=payload.limit)
    run = (
        db.query(EvaluationRun)
        .options(joinedload(EvaluationRun.results))
        .filter(EvaluationRun.id == run.id)
        .first()
    )
    return EvaluationRunOut.model_validate(run)


@router.get("/results", response_model=list[EvaluationRunOut])
def list_results(db: DbSession, _: AdminUser) -> list[EvaluationRunOut]:
    runs = (
        db.query(EvaluationRun)
        .order_by(EvaluationRun.created_at.desc())
        .limit(50)
        .all()
    )
    return [EvaluationRunOut.model_validate(run) for run in runs]


@router.get("/results/{run_id}", response_model=EvaluationRunOut)
def get_result(run_id: int, db: DbSession, _: AdminUser) -> EvaluationRunOut:
    run = (
        db.query(EvaluationRun)
        .options(joinedload(EvaluationRun.results))
        .filter(EvaluationRun.id == run_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return EvaluationRunOut.model_validate(run)


@router.get("/compare", response_model=list[EvaluationComparisonRow])
def compare_runs(db: DbSession, _: AdminUser) -> list[EvaluationComparisonRow]:
    runs = db.query(EvaluationRun).order_by(EvaluationRun.created_at.desc()).limit(20).all()
    rows: list[EvaluationComparisonRow] = []
    for run in runs:
        total = run.total_questions or 1
        rows.append(
            EvaluationComparisonRow(
                run_id=run.id,
                run_name=run.run_name,
                config=json.loads(run.config_json or "{}"),
                retrieval_hit_rate=run.retrieval_hit_rate,
                faithfulness_score=run.faithfulness_score,
                avg_latency_ms=run.avg_latency_ms,
                correct_rate=round(run.correct_answers / total, 4),
                tool_success_rate=run.tool_success_rate,
                escalation_accuracy=run.escalation_accuracy,
            )
        )
    return rows
