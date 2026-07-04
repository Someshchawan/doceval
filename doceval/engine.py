"""Core evaluation engine."""

from __future__ import annotations
from typing import Optional

from doceval.models import EvaluationResult, QualityCheck
from doceval.checks import ALL_CHECKS
from doceval.checks.relevance import check_keyword_coverage


class DocEvaluator:
    """Configurable evaluation engine for AI-generated documentation."""

    def __init__(self, min_length: int = 20, max_length: int = 2000, checks: list | None = None) -> None:
        self.min_length = min_length
        self.max_length = max_length
        self.checks = checks or ALL_CHECKS

    def evaluate(self, query: str, response: str, expected_keywords: Optional[list[str]] = None) -> EvaluationResult:
        result = EvaluationResult(user_query=query, response_text=response)
        for check_fn in self.checks:
            check_result = check_fn(query=query, response=response, min_length=self.min_length, max_length=self.max_length)
            if check_result is not None:
                result.checks.append(check_result)
        if expected_keywords:
            kw_result = check_keyword_coverage(query=query, response=response, expected_keywords=expected_keywords)
            if kw_result is not None:
                result.checks.append(kw_result)
        return result


def evaluate(query: str, response: str, expected_keywords: Optional[list[str]] = None) -> EvaluationResult:
    """Quick evaluate using default settings."""
    return DocEvaluator().evaluate(query, response, expected_keywords)
