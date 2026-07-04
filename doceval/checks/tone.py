"""Tone and voice checks."""

from __future__ import annotations
from doceval.models import QualityCheck

UNCERTAINTY_PHRASES = [
    "i'm not sure", "i don't know", "i cannot", "i can't", "as an ai",
    "i don't have access", "it depends", "i am not able to",
    "please consult", "i apologize", "i'm unable to", "i lack the ability",
]

OVERCONFIDENCE_SIGNALS = [
    "i guarantee", "100% certain", "absolutely guaranteed",
    "there is no way", "impossible to fail", "will definitely work",
    "never fails", "always works perfectly",
]

INAPPROPRIATE_PHRASES = [
    "obviously", "as everyone knows", "any idiot can", "it's simple",
    "just google it", "this is trivial", "you should already know",
    "why don't you just",
]

def check_uncertainty(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower()
    found = [p for p in UNCERTAINTY_PHRASES if p in lower]
    if len(found) >= 2:
        return QualityCheck("uncertainty", False, 0.2, f"Multiple uncertainty signals: {', '.join(found[:3])}.", "tone")
    if len(found) == 1:
        return QualityCheck("uncertainty", True, 0.6, f"Minor uncertainty signal: '{found[0]}'.", "tone")
    return QualityCheck("uncertainty", True, 1.0, "No uncertainty signals detected.", "tone")

def check_confidence_without_evidence(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower()
    found = [p for p in OVERCONFIDENCE_SIGNALS if p in lower]
    if found:
        return QualityCheck("overconfidence", False, 0.3, f"Overconfident language detected ('{found[0]}').", "tone")
    return QualityCheck("overconfidence", True, 1.0, "No overconfidence signals detected.", "tone")

def check_inappropriate_tone(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower()
    found = [p for p in INAPPROPRIATE_PHRASES if p in lower]
    if found:
        return QualityCheck("inappropriate_tone", False, 0.2, f"Condescending language detected ('{found[0]}').", "tone")
    return QualityCheck("inappropriate_tone", True, 1.0, "Tone is appropriate.", "tone")
