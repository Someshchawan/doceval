"""Relevance checks."""

from __future__ import annotations
import re
from doceval.models import QualityCheck

STOP_WORDS = {
    "i", "me", "my", "the", "a", "an", "is", "are", "was", "were",
    "do", "does", "did", "how", "what", "why", "can", "to", "in",
    "of", "and", "or", "it", "this", "that", "for", "on", "with",
    "be", "have", "has", "had", "not", "but", "if", "when", "where",
    "who", "which", "would", "could", "should", "will", "shall",
}

def check_relevance(query: str, response: str, **kwargs) -> QualityCheck:
    query_words = {w.lower() for w in re.findall(r'\b\w+\b', query) if w.lower() not in STOP_WORDS and len(w) > 2}
    lower = response.lower()
    if not query_words:
        return QualityCheck("relevance", True, 0.7, "Query too short for relevance check.", "relevance")
    matches = sum(1 for w in query_words if w in lower)
    ratio = matches / len(query_words)
    if ratio == 0:
        return QualityCheck("relevance", False, 0.0, f"None of the query keywords ({', '.join(list(query_words)[:5])}) appear in the response.", "relevance")
    if ratio < 0.3:
        return QualityCheck("relevance", False, 0.3, f"Only {matches}/{len(query_words)} query keywords found.", "relevance")
    return QualityCheck("relevance", True, round(0.5 + ratio * 0.5, 2), "Response appears relevant to the query.", "relevance")

def check_keyword_coverage(query: str, response: str, expected_keywords: list[str] | None = None, **kwargs) -> QualityCheck | None:
    if not expected_keywords:
        return None
    lower = response.lower()
    found = [kw for kw in expected_keywords if kw.lower() in lower]
    missing = [kw for kw in expected_keywords if kw.lower() not in lower]
    ratio = len(found) / len(expected_keywords) if expected_keywords else 1.0
    if ratio < 0.5:
        return QualityCheck("keyword_coverage", False, round(ratio, 2), f"Missing expected keywords: {', '.join(missing)}", "relevance")
    return QualityCheck("keyword_coverage", True, round(ratio, 2), f"Covered {len(found)}/{len(expected_keywords)} expected keywords.", "relevance")

def check_topic_drift(query: str, response: str, **kwargs) -> QualityCheck:
    sentences = [s.strip() for s in re.split(r'[.!?]+', response) if len(s.strip()) > 20]
    if len(sentences) < 4:
        return QualityCheck("topic_drift", True, 1.0, "Response too short to assess drift.", "relevance")
    query_words = {w.lower() for w in re.findall(r'\b\w+\b', query) if w.lower() not in STOP_WORDS and len(w) > 2}
    if not query_words:
        return QualityCheck("topic_drift", True, 0.7, "Query too short for drift check.", "relevance")
    first_half = " ".join(sentences[:len(sentences)//2]).lower()
    second_half = " ".join(sentences[len(sentences)//2:]).lower()
    first_hits = sum(1 for w in query_words if w in first_half)
    second_hits = sum(1 for w in query_words if w in second_half)
    if first_hits > 0 and second_hits == 0 and len(sentences) >= 4:
        return QualityCheck("topic_drift", False, 0.4, "Response drifts off-topic in second half.", "relevance")
    return QualityCheck("topic_drift", True, 1.0, "No significant topic drift detected.", "relevance")
