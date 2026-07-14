"""
TrustLens AI — citation coverage.

A different question from "is this claim supported" (that's evidence.py).
This module answers: "of all the factual claims in this answer, how many
had ANY evidence retrieved at all?" — a transparency metric, not an
accuracy metric. An answer can have 100% citation coverage and still be
wrong (every claim had sources, they just didn't say what the model
claimed) — that distinction matters, so keep them as separate numbers
in the dashboard rather than merging them into one score.
"""

import re

# Sentences matching these patterns are conversational scaffolding, not
# factual claims, so they shouldn't count against (or for) citation
# coverage. This is a heuristic, not a classifier — good enough to keep
# obvious filler out of the denominator.
NON_FACTUAL_PATTERNS = [
    r"^(great|good|interesting) question",
    r"^(let me|i'll|i will|here's|here is)\b",
    r"^(sure|certainly|of course|absolutely)[,!.]?\s*$",
    r"^(in summary|to summarize|in conclusion|overall)\b",
    r"^(i hope|hope this helps|let me know)\b",
    r"\?$",  # the model asking the user something back, not asserting a fact
]


def is_factual_claim(sentence: str) -> bool:
    """
    Heuristic check: does this sentence look like it's making a factual
    assertion, as opposed to conversational filler?
    """
    stripped = sentence.strip().lower()
    if len(stripped) < 8:  # too short to be a meaningful claim
        return False
    for pattern in NON_FACTUAL_PATTERNS:
        if re.search(pattern, stripped):
            return False
    return True


def compute_citation_coverage(sentence_analyses: list[dict]) -> dict:
    """
    Takes a list of sentence analysis dicts (each with at least
    'sentence' and 'sources' keys) and returns coverage stats.

    Expects each item to look like:
        {"sentence": str, "sources": list[...], ...}
    Adds "is_factual_claim" to each item in place, if not already present.
    """
    factual_sentences = []

    for item in sentence_analyses:
        if "is_factual_claim" not in item:
            item["is_factual_claim"] = is_factual_claim(item["sentence"])
        if item["is_factual_claim"]:
            factual_sentences.append(item)

    if not factual_sentences:
        return {
            "total_factual_claims": 0,
            "claims_with_sources": 0,
            "coverage": None,  # no factual claims to cite — not 0%, genuinely N/A
        }

    claims_with_sources = sum(
        1 for item in factual_sentences if item.get("sources")
    )
    coverage = claims_with_sources / len(factual_sentences)

    return {
        "total_factual_claims": len(factual_sentences),
        "claims_with_sources": claims_with_sources,
        "coverage": round(coverage, 3),
    }


if __name__ == "__main__":
    sample = [
        {"sentence": "Great question! Let me explain.", "sources": []},
        {"sentence": "The Eiffel Tower was completed in 1889.", "sources": [{"url": "..."}]},
        {"sentence": "It stands 330 meters tall.", "sources": []},
        {"sentence": "I hope this helps!", "sources": []},
        {"sentence": "Would you like to know more?", "sources": []},
    ]
    result = compute_citation_coverage(sample)
    print(result)
    for s in sample:
        print(f"  factual={s['is_factual_claim']}  sources={bool(s['sources'])}  -> {s['sentence']}")