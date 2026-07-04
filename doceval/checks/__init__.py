"""Quality check modules for doceval."""

from doceval.checks.content import (
    check_not_empty, check_length, check_structure, check_filler, check_repetition,
)
from doceval.checks.accuracy import (
    check_hallucination, check_error_leak, check_contradiction, check_fabricated_reference,
)
from doceval.checks.relevance import (
    check_relevance, check_keyword_coverage, check_topic_drift,
)
from doceval.checks.tone import (
    check_uncertainty, check_confidence_without_evidence, check_inappropriate_tone,
)

ALL_CHECKS = [
    check_not_empty, check_length, check_structure, check_filler, check_repetition,
    check_hallucination, check_error_leak, check_contradiction, check_fabricated_reference,
    check_relevance, check_topic_drift,
    check_uncertainty, check_confidence_without_evidence, check_inappropriate_tone,
]

__all__ = ["ALL_CHECKS"]
