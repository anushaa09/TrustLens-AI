"""
TrustLens AI — source quality scoring.

Given a URL, estimate how much to trust its domain, using a simple
rule-based tiered system rather than a trained model. This is
intentionally transparent: every score is explainable in one sentence
("it's a .gov domain" / "it's an unrecognized blog"), which matters
more for a trust-facing tool than a marginally more accurate black box.

Honest limitation: domain reputation is a rough proxy, not a guarantee
of accuracy. A government site can be outdated; a blog can be correct.
This module estimates trustworthiness of the SOURCE, not the specific
CLAIM — that's what evidence.py's similarity scoring is for.
"""

from urllib.parse import urlparse

# Tier 1: highest trust — official, primary, or peer-reviewed sources
TIER_1_DOMAINS = {
    "who.int", "nih.gov", "cdc.gov", "nasa.gov", "nature.com",
    "sciencedirect.com", "ncbi.nlm.nih.gov", "un.org", "worldbank.org",
    "europa.eu", "irs.gov", "sec.gov", "fda.gov",
}
TIER_1_SUFFIXES = (".gov", ".edu")

# Tier 2: generally reliable, editorially managed, widely cross-checked
TIER_2_DOMAINS = {
    "wikipedia.org", "reuters.com", "apnews.com", "bbc.com", "bbc.co.uk",
    "mayoclinic.org", "webmd.com", "britannica.com", "nytimes.com",
    "theguardian.com", "npr.org",
}

# Tier 3: useful but community-driven / commercial, variable reliability
TIER_3_DOMAINS = {
    "stackoverflow.com", "medium.com", "quora.com", "reddit.com",
    "forbes.com", "businessinsider.com",
}

# Anything not matched above falls into "unrated" — scored low by default,
# not because it's necessarily wrong, but because we have no basis to
# vouch for it. Being explicit about "unrated" (vs. silently guessing)
# is itself part of the honesty this tool is trying to model.

TIER_SCORES = {
    1: 1.0,
    2: 0.75,
    3: 0.5,
    "unrated": 0.3,
}


def get_domain(url: str) -> str:
    """Extract a clean domain like 'nih.gov' from a full URL."""
    try:
        netloc = urlparse(url).netloc.lower()
        return netloc[4:] if netloc.startswith("www.") else netloc
    except Exception:
        return ""


def score_source_quality(url: str) -> dict:
    """
    Returns {"domain": str, "tier": int|"unrated", "quality_score": float (0-1),
    "quality_stars": int (1-5), "reason": str}
    """
    domain = get_domain(url)

    if domain in TIER_1_DOMAINS or domain.endswith(TIER_1_SUFFIXES):
        tier, reason = 1, "official/government/academic source"
    elif domain in TIER_2_DOMAINS:
        tier, reason = 2, "established editorially-managed source"
    elif domain in TIER_3_DOMAINS:
        tier, reason = 3, "community or commercial source, variable reliability"
    else:
        tier, reason = "unrated", "domain not in our reputation list"

    score = TIER_SCORES[tier]
    stars = max(1, min(5, round(score * 5)))

    return {
        "domain": domain,
        "tier": tier,
        "quality_score": score,
        "quality_stars": stars,
        "reason": reason,
    }


if __name__ == "__main__":
    test_urls = [
        "https://www.nih.gov/some-article",
        "https://en.wikipedia.org/wiki/Python",
        "https://stackoverflow.com/questions/123",
        "https://www.some-random-blog-xyz.com/post",
        "https://www.mit.edu/research",
    ]
    for url in test_urls:
        result = score_source_quality(url)
        print(f"{url}\n  -> {result}\n")