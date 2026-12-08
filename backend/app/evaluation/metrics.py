"""Deterministic and approximate evaluation metrics."""

from __future__ import annotations

import re
from typing import Any


def keyword_overlap_score(answer: str, keywords: list[str]) -> float:
    if not keywords:
        return 0.0
    text = answer.lower()
    hits = sum(1 for kw in keywords if kw.lower() in text)
    return hits / len(keywords)


def is_answer_correct(answer: str, keywords: list[str], threshold: float = 0.4) -> bool:
    """Automated approximation: keyword coverage against expected cues.

    This is NOT human-verified correctness. It is a deterministic proxy suitable
    for regression tracking.
    """
    return keyword_overlap_score(answer, keywords) >= threshold


def retrieval_hit(retrieved_docs: list[dict[str, Any]], expected_source: str | None) -> bool:
    if not expected_source:
        return True
    expected = expected_source.lower()
    for doc in retrieved_docs:
        name = str(doc.get("document_name") or doc.get("document_name".lower()) or "").lower()
        if expected in name or name in expected:
            return True
    return False


def citation_correct(citations: list[dict[str, Any]], expected_source: str | None) -> bool:
    if not expected_source:
        return True
    return retrieval_hit(citations, expected_source)


def faithfulness_proxy(answer: str, context: str) -> float:
    """Approximate faithfulness via token overlap with retrieved context.

    Distinct from human factuality review. Returns 0..1.
    """
    if not answer.strip():
        return 0.0
    if not context.strip():
        # No context: faithfulness undefined; treat cautious refusals as okay.
        refusal = bool(re.search(r"\b(don't|do not|cannot|can't|insufficient|not available)\b", answer, re.I))
        return 0.8 if refusal else 0.2

    answer_tokens = set(re.findall(r"[a-z0-9]+", answer.lower()))
    context_tokens = set(re.findall(r"[a-z0-9]+", context.lower()))
    if not answer_tokens:
        return 0.0
    overlap = len(answer_tokens & context_tokens) / len(answer_tokens)
    return round(min(1.0, overlap * 1.2), 4)


def tool_success(expected_tool: str | None, actual_tool: str | None, tool_result: dict | None) -> bool | None:
    if expected_tool is None:
        return None
    if actual_tool != expected_tool:
        return False
    if tool_result is None:
        return False
    return bool(tool_result.get("success"))


def escalation_match(expected: bool, actual: bool) -> bool:
    return expected == actual
