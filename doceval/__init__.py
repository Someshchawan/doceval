"""
doceval: Open-source framework for evaluating AI-generated documentation quality.

Usage:
    from doceval import evaluate

    result = evaluate("How do I reset my password?", response_text)
    print(result.summary())
"""

__version__ = "0.1.0"

from doceval.engine import evaluate, DocEvaluator
from doceval.models import EvaluationResult, QualityCheck

__all__ = ["evaluate", "DocEvaluator", "EvaluationResult", "QualityCheck"]
