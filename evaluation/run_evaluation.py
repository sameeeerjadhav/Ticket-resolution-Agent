"""CLI entrypoint for offline evaluation runs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.database.session import SessionLocal, init_db  # noqa: E402
from app.evaluation.runner import EvaluationRunner  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Run support-agent evaluation suite")
    parser.add_argument("--run-name", default="cli-run")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--top-k", type=int, default=None)
    parser.add_argument("--threshold", type=float, default=None)
    args = parser.parse_args()

    init_db()
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
        if not admin:
            raise SystemExit("No admin user found. Start the API once to seed demo users.")
        config = {}
        if args.top_k is not None:
            config["top_k"] = args.top_k
        if args.threshold is not None:
            config["similarity_threshold"] = args.threshold
        runner = EvaluationRunner(db, admin)
        run = runner.run(run_name=args.run_name, config=config or None, limit=args.limit)
        print(
            json.dumps(
                {
                    "run_id": run.id,
                    "total": run.total_questions,
                    "correct": run.correct_answers,
                    "failed": run.failed_answers,
                    "retrieval_hit_rate": run.retrieval_hit_rate,
                    "faithfulness_score": run.faithfulness_score,
                    "avg_latency_ms": run.avg_latency_ms,
                    "tool_success_rate": run.tool_success_rate,
                    "escalation_accuracy": run.escalation_accuracy,
                },
                indent=2,
            )
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
