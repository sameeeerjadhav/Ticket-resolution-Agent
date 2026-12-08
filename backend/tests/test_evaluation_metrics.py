"""Unit tests for evaluation metric helpers."""

from app.evaluation.metrics import (
    faithfulness_proxy,
    is_answer_correct,
    keyword_overlap_score,
    retrieval_hit,
)


def test_keyword_overlap_and_correctness() -> None:
    answer = "Use Forgot password and check your email for the reset link."
    assert keyword_overlap_score(answer, ["forgot password", "email", "reset"]) >= 0.9
    assert is_answer_correct(answer, ["forgot password", "email"])


def test_retrieval_hit() -> None:
    docs = [{"document_name": "01_account_login_password.md"}]
    assert retrieval_hit(docs, "01_account_login_password.md")
    assert not retrieval_hit(docs, "02_subscription_billing_faqs.md")


def test_faithfulness_proxy_with_context() -> None:
    score = faithfulness_proxy(
        "Reset your password using the forgot password link.",
        "Forgot password steps help users reset your password.",
    )
    assert score > 0.3
