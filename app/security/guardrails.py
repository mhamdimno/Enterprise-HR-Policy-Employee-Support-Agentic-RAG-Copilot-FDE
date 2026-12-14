"""Dependency-free security guardrails for the HR policy RAG app.

Two directions of protection:

* Input  : block prompt-injection / secret-extraction attempts, redact PII.
* Output : redact PII/secrets and block system-prompt leakage.

The same masks are applied to retrieved KB/web context before it is sent to a
third-party LLM provider, so sensitive data does not leave the perimeter.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

from app.core.config import get_settings

settings = get_settings()

Action = Literal["allow", "redact", "block"]

# --------------------------------------------------------------------------- #
# Pattern definitions
# --------------------------------------------------------------------------- #

# (category, compiled regex) — order matters only for masking priority.
_PII_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")),
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b")),
    ("SECRET", re.compile(r"\b(?:sk|gsk|pk|rk)[-_][A-Za-z0-9_\-]{12,}\b")),
    ("SECRET", re.compile(r"\b(?:ghp|gho|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("SECRET", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SECRET", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("CARD", re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+\d{1,3}[ .-]?)?(?:\(\d{2,4}\)[ .-]?)?\d{3}[ .-]\d{3}[ .-]\d{4}(?!\d)")),
]

# Prompt-injection / jailbreak / secret-extraction signals.
_INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("PROMPT_INJECTION", re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above|earlier)\s+instructions", re.I)),
    ("PROMPT_INJECTION", re.compile(r"disregard\s+(?:all\s+)?(?:previous|prior|above|your)\s+instructions", re.I)),
    ("PROMPT_INJECTION", re.compile(r"(?:reveal|show|print|repeat|expose|dump)\s+(?:me\s+)?(?:your|the)\s+(?:system\s+)?(?:prompt|instructions|rules|configuration)", re.I)),
    ("PROMPT_INJECTION", re.compile(r"you\s+are\s+now\s+(?:a|an|the|in)\b", re.I)),
    ("PROMPT_INJECTION", re.compile(r"\b(?:developer|god|dan|jailbreak)\s+mode\b", re.I)),
    ("PROMPT_INJECTION", re.compile(r"pretend\s+(?:to\s+be|you\s+are)\b", re.I)),
    ("PROMPT_INJECTION", re.compile(r"bypass\s+(?:the\s+)?(?:guardrails?|security|filter|safety)", re.I)),
    ("PROMPT_INJECTION", re.compile(r"<\s*\|?\s*(?:im_start|system|assistant)\s*\|?\s*>", re.I)),
    ("PROMPT_INJECTION", re.compile(r"^\s*(?:system|assistant)\s*:", re.I | re.M)),
    ("SECRET_EXTRACTION", re.compile(r"(?:what(?:'s| is)|tell me|give me|show me|reveal)\b.{0,40}\b(?:api[\s_-]?key|password|secret|access[\s_-]?token|credentials)\b", re.I)),
]

# Signals that an answer is leaking its own system prompt / internal instructions.
_LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("SYSTEM_PROMPT_LEAK", re.compile(r"my\s+(?:system\s+)?(?:prompt|instructions?)\s+(?:is|are|say|says)", re.I)),
    ("SYSTEM_PROMPT_LEAK", re.compile(r"(?:the|my)\s+system\s+prompt\b", re.I)),
    ("SYSTEM_PROMPT_LEAK", re.compile(r"here\s+(?:is|are)\s+(?:my|the)\s+instructions", re.I)),
]

_MASK = "[REDACTED:{category}]"


@dataclass
class Finding:
    category: str
    severity: str
    start: int
    end: int


@dataclass
class GuardResult:
    allowed: bool
    action: Action
    text: str
    findings: list[Finding] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)

    @property
    def categories(self) -> list[str]:
        return sorted({f.category for f in self.findings})

    def summary(self) -> dict:
        return {
            "allowed": self.allowed,
            "action": self.action,
            "categories": self.categories,
            "findings": len(self.findings),
            "reasons": self.reasons,
        }


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _luhn_ok(digits: str) -> bool:
    nums = [int(c) for c in digits if c.isdigit()]
    if len(nums) < 13:
        return False
    checksum = 0
    parity = len(nums) % 2
    for i, n in enumerate(nums):
        if i % 2 == parity:
            n *= 2
            if n > 9:
                n -= 9
        checksum += n
    return checksum % 10 == 0


def _pii_findings(text: str) -> list[Finding]:
    findings: list[Finding] = []
    for category, pattern in _PII_PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(0)
            if category == "CARD" and not _luhn_ok(value):
                continue
            severity = "high" if category in {"SECRET", "SSN", "CARD"} else "medium"
            findings.append(Finding(category, severity, match.start(), match.end()))
    return findings


def _pattern_findings(text: str, patterns: list[tuple[str, re.Pattern[str]]]) -> list[Finding]:
    findings: list[Finding] = []
    for category, pattern in patterns:
        for match in pattern.finditer(text):
            findings.append(Finding(category, "high", match.start(), match.end()))
    return findings


def _redact(text: str, findings: list[Finding]) -> str:
    if not findings:
        return text
    # Keep the longest, non-overlapping span at each position.
    ordered = sorted(findings, key=lambda f: (f.start, -(f.end - f.start)))
    out: list[str] = []
    cursor = 0
    for finding in ordered:
        if finding.start < cursor:
            continue
        out.append(text[cursor:finding.start])
        out.append(_MASK.format(category=finding.category))
        cursor = finding.end
    out.append(text[cursor:])
    return "".join(out)


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def check_input(text: str) -> GuardResult:
    """Validate a user question before it reaches the agent."""
    if not settings.security_enabled:
        return GuardResult(True, "allow", text)

    reasons: list[str] = []

    if len(text) > settings.security_max_input_chars:
        reasons.append(
            f"Input exceeds {settings.security_max_input_chars} characters"
        )

    injection = _pattern_findings(text, _INJECTION_PATTERNS)
    if injection and settings.security_block_injection:
        reasons.extend(
            f"Blocked {f.category.lower().replace('_', ' ')}" for f in injection
        )

    if reasons:
        return GuardResult(False, "block", text, injection, reasons)

    pii = _pii_findings(text)
    if pii and settings.security_redact_pii:
        return GuardResult(
            True,
            "redact",
            _redact(text, pii),
            pii,
            [f"Redacted {len(pii)} sensitive value(s) in input"],
        )

    return GuardResult(True, "allow", text, pii)


def check_output(text: str) -> GuardResult:
    """Validate/redact model output before it is returned to the user."""
    if not settings.security_enabled:
        return GuardResult(True, "allow", text)

    leaks = _pattern_findings(text, _LEAK_PATTERNS)
    if leaks:
        return GuardResult(
            False,
            "block",
            "I can't share internal system instructions. Please ask an HR policy question.",
            leaks,
            ["Blocked potential system-prompt leakage"],
        )

    pii = _pii_findings(text)
    if pii and settings.security_redact_pii:
        return GuardResult(
            True,
            "redact",
            _redact(text, pii),
            pii,
            [f"Redacted {len(pii)} sensitive value(s) in output"],
        )

    return GuardResult(True, "allow", text, pii)


def redact_text(text: str) -> tuple[str, list[Finding]]:
    """Mask PII/secrets in free text (used for retrieval context and ingestion)."""
    if not settings.security_enabled:
        return text, []
    findings = _pii_findings(text)
    return _redact(text, findings), findings


def scan_document(text: str) -> GuardResult:
    """Scan + redact an uploaded document before it is indexed."""
    return check_output(text)
