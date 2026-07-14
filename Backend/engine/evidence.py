"""
TrustLens AI — evidence retrieval and scoring.

Same core idea as the original Confidence Mirror's evidence logic:
search the web for a sentence's claim, embed the retrieved snippets,
and score how well the best match supports the claim.

What's new in this version: retrieved results are wrapped into full
Source objects (via source_quality.py) so the dashboard can show not
just "supported / not supported" but WHERE the evidence came from and
how much to trust that source.
"""

import os
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from tavily import TavilyClient

from engine.source_quality import score_source_quality

load_dotenv()

EMBED_MODEL = SentenceTransformer("all-MiniLM-L6-v2")


def get_tavily_client() -> TavilyClient:
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No TAVILY_API_KEY found. Set it in your .env file. "
            "Get a free key at https://tavily.com"
        )
    return TavilyClient(api_key=api_key)


def retrieve_evidence(query: str, max_results: int = 4) -> list[dict]:
    """
    Search the web for a claim/sentence. Returns raw results as dicts
    with content, url, and title. Fails soft: returns [] on any error
    so the rest of the pipeline can keep running.
    """
    try:
        client = get_tavily_client()
        response = client.search(query=query, max_results=max_results)
        return [
            {
                "content": r.get("content", ""),
                "url": r.get("url", ""),
                "title": r.get("title", ""),
            }
            for r in response.get("results", [])
            if r.get("content")
        ]
    except Exception as e:
        print(f"  ! evidence retrieval failed for '{query}': {e}")
        return []


def score_evidence_support(sentence: str, evidence: list[dict]) -> float:
    """
    Returns the highest semantic similarity between the sentence and any
    retrieved snippet. -1.0 is a sentinel meaning "nothing retrieved"
    (distinct from "retrieved but didn't match" which would be near 0).
    """
    if not evidence:
        return -1.0

    sentence_emb = EMBED_MODEL.encode([sentence])[0]
    snippets = [e["content"] for e in evidence]
    snippet_embs = EMBED_MODEL.encode(snippets)

    sims = snippet_embs @ sentence_emb / (
        np.linalg.norm(snippet_embs, axis=1) * np.linalg.norm(sentence_emb) + 1e-8
    )
    return float(np.max(sims))


def build_sources(evidence: list[dict], sentence: str, top_k: int = 3) -> list[dict]:
    """
    Convert raw retrieved evidence into ranked Source-shaped dicts,
    combining each snippet's relevance to THIS sentence with its
    domain's quality tier. Returns the top_k most relevant, each
    annotated with quality info from source_quality.py.

    Output shape matches the `Source` pydantic model in schemas.py:
    {title, url, snippet, domain, quality_score, quality_stars}
    """
    if not evidence:
        return []

    sentence_emb = EMBED_MODEL.encode([sentence])[0]
    scored = []
    for e in evidence:
        snippet_emb = EMBED_MODEL.encode([e["content"]])[0]
        relevance = float(
            snippet_emb @ sentence_emb
            / (np.linalg.norm(snippet_emb) * np.linalg.norm(sentence_emb) + 1e-8)
        )
        quality = score_source_quality(e["url"])
        scored.append({
            "title": e["title"] or quality["domain"],
            "url": e["url"],
            "snippet": e["content"][:300],
            "domain": quality["domain"],
            "quality_score": quality["quality_score"],
            "quality_stars": quality["quality_stars"],
            "_relevance": relevance,  # internal, used only for ranking below
        })

    # rank by relevance to this specific sentence, not just quality —
    # a highly relevant unrated blog still matters more here than an
    # irrelevant .gov page that happened to get retrieved
    scored.sort(key=lambda s: s["_relevance"], reverse=True)
    top = scored[:top_k]
    for s in top:
        del s["_relevance"]
    return top


if __name__ == "__main__":
    test_sentence = "The Great Barrier Reef is located off the coast of Australia."
    evidence = retrieve_evidence(test_sentence)
    print(f"Retrieved {len(evidence)} results\n")

    score = score_evidence_support(test_sentence, evidence)
    print(f"Evidence support score: {score}\n")

    sources = build_sources(evidence, test_sentence)
    for s in sources:
        print(f"- [{s['quality_stars']}★] {s['domain']}: {s['snippet'][:100]}...")