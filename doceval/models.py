"""Data models for evaluation results."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class QualityCheck:
    """Result of a single quality check."""
    name: str
    passed: bool
    score: float
    reason: str
    category: str = "general"

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "passed": self.passed,
            "score": self.score,
            "reason": self.reason,
            "category": self.category,
        }


@dataclass
class EvaluationResult:
    """Aggregated result of all quality checks on a single response."""
    user_query: str
    response_text: str
    checks: list[QualityCheck] = field(default_factory=list)

    HARD_GATES: set[str] = field(
        default_factory=lambda: {"not_empty", "hallucination_risk", "error_leak"}
    )

    @property
    def overall_score(self) -> float:
        if not self.checks:
            return 0.0
        return round(sum(c.score for c in self.checks) / len(self.checks), 2)

    @property
    def passed(self) -> bool:
        for check in self.checks:
            if check.name in self.HARD_GATES and not check.passed:
                return False
        return self.overall_score >= 0.6

    @property
    def failed_checks(self) -> list[QualityCheck]:
        return [c for c in self.checks if not c.passed]

    @property
    def passed_checks(self) -> list[QualityCheck]:
        return [c for c in self.checks if c.passed]

    def summary(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        lines = [
            f"doceval: {status} (score: {self.overall_score})",
            f"Query: {self.user_query[:80]}",
            f"Response: {self.response_text[:80]}...",
            "",
        ]
        for check in self.checks:
            icon = "PASS" if check.passed else "FAIL"
            lines.append(f"  [{icon}] {check.name} ({check.score}) -- {check.reason}")
        if self.failed_checks:
            lines.append("")
            lines.append(f"Issues: {len(self.failed_checks)} check(s) failed.")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "passed": self.passed,
            "overall_score": self.overall_score,
            "query": self.user_query,
            "checks": [c.to_dict() for c in self.checks],
            "failed_count": len(self.failed_checks),
        }

    def to_json(self) -> str:
        import json
        return json.dumps(self.to_dict(), indent=2)
