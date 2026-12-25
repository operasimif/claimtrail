"""Evidence scoring for ClaimTrail.

Pure functions, no network. Given a claim and a list of web results,
produce a transparent verdict: every point is explained, nothing is a
black box. This is the part anyone can audit, fork, and improve.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from urllib.parse import urlparse

# Phrases that, in a crypto/airdrop context, almost always mean a scam
# or a reckless promise. Matching one does not prove fraud; it lowers
# trust and is reported so a human can look closer.
RED_FLAGS = [
    "seed phrase",
    "recovery phrase",
    "private key",
    "guaranteed profit",
    "guaranteed returns",
    "double your",
    "send 1 get 2",
    "connect wallet to claim urgently",
    "limited time only claim now",
    "no risk",
    "100% safe investment",
]

# Domains that count as independent corroboration rather than the
# project talking about itself.
TRUSTED_SUFFIXES = (".gov", ".edu", ".org")
KNOWN_NEWS = {
    "coindesk.com", "cointelegraph.com", "theblock.co", "decrypt.co",
    "reuters.com", "bloomberg.com", "github.com", "docs.google.com",
}


@dataclass
class Evidence:
    title: str
    url: str
    snippet: str = ""
    published: str | None = None  # ISO date, if the search API gives one

    @property
    def domain(self) -> str:
        host = urlparse(self.url).hostname or ""
        return host[4:] if host.startswith("www.") else host


@dataclass
class Verdict:
    claim: str
    score: int  # 0..100
    level: str  # strong | moderate | weak | unsupported | risky
    reasons: list[str] = field(default_factory=list)
    red_flags: list[str] = field(default_factory=list)
    sources: int = 0
    independent_sources: int = 0

    def to_dict(self) -> dict:
        return {
            "claim": self.claim,
            "score": self.score,
            "level": self.level,
            "reasons": self.reasons,
            "red_flags": self.red_flags,
            "sources": self.sources,
            "independent_sources": self.independent_sources,
        }


def _find_red_flags(text: str) -> list[str]:
    low = text.lower()
    return [flag for flag in RED_FLAGS if flag in low]


def score_evidence(
    claim: str,
    evidence: list[Evidence],
    official_domain: str | None = None,
    today: date | None = None,
) -> Verdict:
    """Score how well web evidence supports a claim.

    Points (max 100, every point explained in ``reasons``):
      +30  at least one result on the official domain
      +25  independent corroboration (news / .org / .gov / .edu / GitHub)
      +20  source diversity (3+ distinct domains)
      +15  recency (a result published within the last 180 days)
      +10  results actually mention the claim's key terms
      -25  per red-flag phrase, capped at -50
    """
    today = today or date.today()
    reasons: list[str] = []
    score = 0

    domains = {e.domain for e in evidence if e.domain}
    independent = {
        d for d in domains
        if d in KNOWN_NEWS or d.endswith(TRUSTED_SUFFIXES)
    }
    if official_domain:
        official_domain = official_domain.lower().removeprefix("www.")
        independent.discard(official_domain)

    if official_domain and official_domain in domains:
        score += 30
        reasons.append(f"+30 official domain {official_domain} appears in results")
    elif official_domain:
        reasons.append(f"+0 official domain {official_domain} NOT found in results")

    if independent:
        score += 25
        reasons.append(
            f"+25 independent corroboration from {', '.join(sorted(independent))}"
        )
    else:
        reasons.append("+0 no independent source (news/.org/.gov/.edu/GitHub)")

    if len(domains) >= 3:
        score += 20
        reasons.append(f"+20 source diversity: {len(domains)} distinct domains")
    elif domains:
        points = 7 * len(domains)
        score += points
        reasons.append(f"+{points} source diversity: {len(domains)} distinct domain(s)")

    recent = False
    for e in evidence:
        if not e.published:
            continue
        try:
            published = date.fromisoformat(e.published[:10])
        except ValueError:
            continue
        if 0 <= (today - published).days <= 180:
            recent = True
            break
    if recent:
        score += 15
        reasons.append("+15 at least one result published within 180 days")
    else:
        reasons.append("+0 no dated result within 180 days")

    terms = {t for t in re.findall(r"[a-z0-9]{4,}", claim.lower())}
    haystack = " ".join(f"{e.title} {e.snippet}" for e in evidence).lower()
    hits = {t for t in terms if t in haystack}
    if terms and len(hits) >= max(1, len(terms) // 2):
        score += 10
        reasons.append(f"+10 results mention claim terms: {', '.join(sorted(hits))}")
    else:
        reasons.append("+0 results barely mention the claim's terms")

    flags: list[str] = []
    for e in evidence:
        for flag in _find_red_flags(f"{e.title} {e.snippet}"):
            if flag not in flags:
                flags.append(flag)
    if flags:
        penalty = min(50, 25 * len(flags))
        score -= penalty
        reasons.append(f"-{penalty} red-flag phrases: {', '.join(flags)}")

    score = max(0, min(100, score))
    if flags and score < 40:
        level = "risky"
    elif score >= 75:
        level = "strong"
    elif score >= 50:
        level = "moderate"
    elif score >= 25:
        level = "weak"
    else:
        level = "unsupported"

    return Verdict(
        claim=claim,
        score=score,
        level=level,
        reasons=reasons,
        red_flags=flags,
        sources=len(evidence),
        independent_sources=len(independent),
    )
