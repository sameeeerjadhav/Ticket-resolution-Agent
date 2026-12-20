"""Evaluation runner that executes the dataset against the live agent."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.agents.orchestrator import SupportAgentOrchestrator
from app.core.config import settings
from app.evaluation.metrics import (
    citation_correct,
    escalation_match,
    faithfulness_proxy,
    is_answer_correct,
    retrieval_hit,
    tool_success,
)
from app.models.evaluation import EvaluationResult, EvaluationRun
from app.models.user import User
from app.schemas.chat import ChatRequest

logger = logging.getLogger(__name__)

_BACKEND_ROOT = Path(__file__).resolve().parents[2]
_REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET = (
    (_BACKEND_ROOT / "evaluation" / "dataset.json")
    if (_BACKEND_ROOT / "evaluation" / "dataset.json").exists()
    else (_REPO_ROOT / "evaluation" / "dataset.json")
)


class EvaluationRunner:
    def __init__(self, db: Session, user: User, dataset_path: Path | None = None):
        self.db = db
        self.user = user
        self.dataset_path = dataset_path or DEFAULT_DATASET

    def load_cases(self, limit: int | None = None) -> list[dict[str, Any]]:
        payload = json.loads(self.dataset_path.read_text(encoding="utf-8"))
        cases = payload.get("cases", [])
        if limit:
            cases = cases[:limit]
        return cases

    def run(
        self,
        run_name: str = "default-run",
        config: dict[str, Any] | None = None,
        limit: int | None = None,
    ) -> EvaluationRun:
        if config is None:
            from app.rag.embeddings import get_embedding_service

            embedder = get_embedding_service()
            config = {
                "chunk_size": settings.chunk_size,
                "chunk_overlap": settings.chunk_overlap,
                "top_k": settings.retrieval_top_k,
                "similarity_threshold": embedder.similarity_threshold,
                "embedding_model": embedder.model_name,
                "llm_model": settings.gemini_model,
                "prompt_version": "v1",
            }
        cases = self.load_cases(limit=limit)
        run = EvaluationRun(
            run_name=run_name,
            config_json=json.dumps(config),
            total_questions=len(cases),
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)

        correct = 0
        failed = 0
        retrieval_hits = 0
        retrieval_considered = 0
        faithfulness_scores: list[float] = []
        latencies: list[float] = []
        tool_considered = 0
        tool_ok = 0
        escalation_considered = 0
        escalation_ok = 0

        agent = SupportAgentOrchestrator(self.db, self.user)

        for case in cases:
            response = agent.handle(ChatRequest(message=case["question"]))
            # Mirror the UI flow: sensitive tools (e.g. create_ticket) ask for
            # confirmation first, so the evaluator confirms like a student would.
            if response.requires_confirmation and response.pending_tool:
                response = agent.handle(
                    ChatRequest(
                        message="Confirmed",
                        session_id=response.session_id,
                        confirm_action=True,
                        pending_tool=response.pending_tool,
                    )
                )
            answer = response.answer or ""
            retrieved = [c.model_dump() for c in response.retrieved_documents]
            citations = [c.model_dump() for c in response.citations]
            context = " ".join(c.get("excerpt", "") for c in retrieved)

            keywords = case.get("expected_keywords") or []
            answer_ok = is_answer_correct(answer, keywords)
            source = case.get("expected_source")
            hit = retrieval_hit(retrieved, source)
            cite_ok = citation_correct(citations, source)
            faith = faithfulness_proxy(answer, context)
            t_ok = tool_success(
                case.get("expected_tool"),
                response.tool_used,
                response.tool_result,
            )
            esc_ok = escalation_match(
                bool(case.get("expected_escalation")),
                bool(response.needs_escalation),
            )

            if answer_ok:
                correct += 1
            else:
                failed += 1

            if source:
                retrieval_considered += 1
                if hit:
                    retrieval_hits += 1

            faithfulness_scores.append(faith)
            latencies.append(response.latency_ms)

            if case.get("expected_tool"):
                tool_considered += 1
                if t_ok:
                    tool_ok += 1

            escalation_considered += 1
            if esc_ok:
                escalation_ok += 1

            self.db.add(
                EvaluationResult(
                    run_id=run.id,
                    question_id=case["id"],
                    question=case["question"],
                    expected_answer=case.get("expected_answer") or "",
                    actual_answer=answer,
                    is_correct=answer_ok,
                    retrieval_hit=hit,
                    citation_correct=cite_ok,
                    faithfulness=faith,
                    tool_expected=case.get("expected_tool"),
                    tool_actual=response.tool_used,
                    tool_success=t_ok,
                    expected_escalation=bool(case.get("expected_escalation")),
                    actual_escalation=bool(response.needs_escalation),
                    latency_ms=response.latency_ms,
                    notes=case.get("category"),
                )
            )

        run.correct_answers = correct
        run.failed_answers = failed
        run.retrieval_hit_rate = (
            round(retrieval_hits / retrieval_considered, 4) if retrieval_considered else 0.0
        )
        run.faithfulness_score = (
            round(sum(faithfulness_scores) / len(faithfulness_scores), 4)
            if faithfulness_scores
            else 0.0
        )
        run.avg_latency_ms = (
            round(sum(latencies) / len(latencies), 2) if latencies else 0.0
        )
        run.tool_success_rate = (
            round(tool_ok / tool_considered, 4) if tool_considered else 0.0
        )
        run.escalation_accuracy = (
            round(escalation_ok / escalation_considered, 4) if escalation_considered else 0.0
        )
        self.db.commit()
        self.db.refresh(run)
        logger.info(
            "Evaluation run %s complete: %s/%s correct",
            run.id,
            correct,
            len(cases),
        )
        return run
