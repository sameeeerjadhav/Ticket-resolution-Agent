"""Evaluation schemas."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class EvaluationRunRequest(BaseModel):
    run_name: str = Field(default="default-run", max_length=120)
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None
    top_k: Optional[int] = None
    similarity_threshold: Optional[float] = None
    prompt_version: str = "v1"
    limit: Optional[int] = Field(default=None, ge=1, le=200)


class EvaluationResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    question_id: str
    question: str
    expected_answer: str
    actual_answer: str
    is_correct: bool
    retrieval_hit: bool
    citation_correct: bool
    faithfulness: float
    tool_expected: Optional[str]
    tool_actual: Optional[str]
    tool_success: Optional[bool]
    expected_escalation: bool
    actual_escalation: bool
    latency_ms: float
    notes: Optional[str]


class EvaluationRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    run_name: str
    config_json: str
    total_questions: int
    correct_answers: int
    failed_answers: int
    retrieval_hit_rate: float
    faithfulness_score: float
    avg_latency_ms: float
    tool_success_rate: float
    escalation_accuracy: float
    created_at: datetime
    results: list[EvaluationResultOut] = Field(default_factory=list)


class EvaluationComparisonRow(BaseModel):
    run_id: int
    run_name: str
    config: dict[str, Any]
    retrieval_hit_rate: float
    faithfulness_score: float
    avg_latency_ms: float
    correct_rate: float
    tool_success_rate: float
    escalation_accuracy: float
