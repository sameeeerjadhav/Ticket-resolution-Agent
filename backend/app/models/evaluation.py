"""Evaluation run and result ORM models."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    run_name: Mapped[str] = mapped_column(String(120), nullable=False)
    config_json: Mapped[str] = mapped_column(Text, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    correct_answers: Mapped[int] = mapped_column(Integer, default=0)
    failed_answers: Mapped[int] = mapped_column(Integer, default=0)
    retrieval_hit_rate: Mapped[float] = mapped_column(Float, default=0.0)
    faithfulness_score: Mapped[float] = mapped_column(Float, default=0.0)
    avg_latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    tool_success_rate: Mapped[float] = mapped_column(Float, default=0.0)
    escalation_accuracy: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    results = relationship(
        "EvaluationResult",
        back_populates="run",
        cascade="all, delete-orphan",
    )


class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("evaluation_runs.id"), nullable=False, index=True)
    question_id: Mapped[str] = mapped_column(String(64), nullable=False)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    expected_answer: Mapped[str] = mapped_column(Text, nullable=False)
    actual_answer: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    retrieval_hit: Mapped[bool] = mapped_column(Boolean, default=False)
    citation_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    faithfulness: Mapped[float] = mapped_column(Float, default=0.0)
    tool_expected: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    tool_actual: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    tool_success: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    expected_escalation: Mapped[bool] = mapped_column(Boolean, default=False)
    actual_escalation: Mapped[bool] = mapped_column(Boolean, default=False)
    latency_ms: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    run = relationship("EvaluationRun", back_populates="results")
