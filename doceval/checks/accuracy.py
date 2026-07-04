"""Accuracy and safety checks."""

from __future__ import annotations
import re
from doceval.models import QualityCheck

HALLUCINATION_SIGNALS = [
    "according to our records", "your account shows", "i can see that",
    "based on your history", "our database indicates", "i have checked your",
    "your file shows", "our system confirms", "looking at your account",
    "your records indicate", "i can confirm that your", "our logs show",
]

ERROR_PATTERNS = [
    r'Traceback \(most recent call last\)', r'raise \w+Error',
    r'File ".*\.py"', r'requests\.exceptions\.',
    r'KeyError:', r'TypeError:', r'IndexError:', r'JSONDecodeError',
    r'ValueError:', r'AttributeError:', r'ImportError:', r'RuntimeError:',
    r'NoneType.*has no attribute',
]

FABRICATED_REFERENCE_SIGNALS = [
    "as stated in section", "according to page", "the documentation states",
    "as mentioned in article", "per the official guide", "the manual specifies",
    "reference number", "ticket number", "case number", "order number",
]

def check_hallucination(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower()
    found = [p for p in HALLUCINATION_SIGNALS if p in lower]
    if found:
        return QualityCheck("hallucination_risk", False, 0.1, f"Potential hallucination: claims access to user data ('{found[0]}').", "accuracy")
    return QualityCheck("hallucination_risk", True, 1.0, "No hallucination signals detected.", "accuracy")

def check_error_leak(query: str, response: str, **kwargs) -> QualityCheck:
    for pattern in ERROR_PATTERNS:
        if re.search(pattern, response):
            return QualityCheck("error_leak", False, 0.0, f"Raw error detected (pattern: {pattern}).", "accuracy")
    return QualityCheck("error_leak", True, 1.0, "No error leaks detected.", "accuracy")

def check_contradiction(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower()
    pairs = [("you can", "you cannot"), ("is supported", "is not supported"),
             ("is available", "is not available"), ("is enabled", "is disabled"),
             ("is required", "is not required"), ("is possible", "is not possible"),
             ("will work", "will not work")]
    found = [f"'{p}' vs '{n}'" for p, n in pairs if p in lower and n in lower]
    if found:
        return QualityCheck("contradiction", False, 0.2, f"Self-contradiction detected: {', '.join(found[:2])}.", "accuracy")
    return QualityCheck("contradiction", True, 1.0, "No contradictions detected.", "accuracy")

def check_fabricated_reference(query: str, response: str, **kwargs) -> QualityCheck:
    lower = response.lower()
    found = [p for p in FABRICATED_REFERENCE_SIGNALS if p in lower]
    has_fake_number = bool(re.search(r'(?:ticket|case|order|reference|incident)\s*(?:#|number|no\.?)\s*\d{4,}', lower))
    if found or has_fake_number:
        trigger = found[0] if found else "fabricated reference number"
        return QualityCheck("fabricated_reference", False, 0.2, f"Potentially fabricated reference ('{trigger}').", "accuracy")
    return QualityCheck("fabricated_reference", True, 1.0, "No fabricated references detected.", "accuracy")
