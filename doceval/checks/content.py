"""Content quality checks."""

from __future__ import annotations
import re
from doceval.models import QualityCheck

FILLER_PHRASES = [
    "great question", "that's a great question", "sure, i'd be happy to",
    "absolutely", "of course", "no problem at all", "certainly",
    "happy to help", "thanks for asking", "good question",
]

def check_not_empty(query: str, response: str, min_length: int = 20, **kwargs) -> QualityCheck:
    text = response.strip()
    if not text:
        return QualityCheck("not_empty", False, 0.0, "Response is empty.", "content")
    if len(text) < min_length:
        return QualityCheck("not_empty", False, 0.2, f"Response is only {len(text)} characters, below {min_length} char minimum.", "content")
    return QualityCheck("not_empty", True, 1.0, "Response has sufficient content.", "content")

def check_length(query: str, response: str, max_length: int = 2000, **kwargs) -> QualityCheck:
    length = len(response.strip())
    if length > max_length:
        return QualityCheck("length", False, 0.3, f"Response is {length} chars, exceeding {max_length} char maximum.", "content")
    return QualityCheck("length", True, 1.0, "Response length is acceptable.", "content")

def check_structure(query: str, response: str, **kwargs) -> QualityCheck:
    has_steps = bool(re.search(r'^\s*\d+[\.\)]\s', response, re.MULTILINE))
    has_bullets = bool(re.search(r'^\s*[-*]\s', response, re.MULTILINE))
    has_paragraphs = response.strip().count('\n\n') >= 1
    has_headings = bool(re.search(r'^\s*#{1,3}\s', response, re.MULTILINE))
    signals = sum([has_steps, has_bullets, has_paragraphs, has_headings])
    if signals == 0:
        return QualityCheck("structure", False, 0.4, "No formatting structure detected.", "content")
    return QualityCheck("structure", True, min(1.0, 0.5 + signals * 0.2), f"Response uses {signals} structural element(s).", "content")

def check_filler(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower().strip()
    found = [p for p in FILLER_PHRASES if lower.startswith(p)]
    if found:
        return QualityCheck("filler", False, 0.5, f"Response starts with filler ('{found[0]}').", "content")
    return QualityCheck("filler", True, 1.0, "No excessive filler detected.", "content")

def check_repetition(query: str, response: str, **kwargs) -> QualityCheck:
    sentences = [s.strip().lower() for s in re.split(r'[.!?]+', response) if s.strip()]
    if len(sentences) < 2:
        return QualityCheck("repetition", True, 1.0, "Too short to assess repetition.", "content")
    seen = {}
    duplicates = 0
    for s in sentences:
        if len(s) > 20:
            if s in seen:
                duplicates += 1
            seen[s] = True
    if duplicates >= 2:
        return QualityCheck("repetition", False, 0.3, f"Found {duplicates} repeated sentences.", "content")
    if duplicates == 1:
        return QualityCheck("repetition", True, 0.7, "One repeated sentence detected.", "content")
    return QualityCheck("repetition", True, 1.0, "No repetition detected.", "content")
