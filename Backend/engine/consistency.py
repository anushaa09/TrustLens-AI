"""
TrustLens AI — self-consistency scoring.

Ask the model the same question N times, then measure how much those
regenerations agree with each other in MEANING (via embeddings), not
exact wording.

High agreement -> model states this claim the same way every time -> likely reliable
Low agreement  -> answers scatter -> likely a guess/fabrication

This measures the model's CERTAINTY, not TRUTH. A model can be
consistently wrong — that's exactly the blind spot evidence.py's
retrieval-based scoring exists to catch. Neither signal alone is
enough; the dashboard shows both.
"""

import os
import re
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from groq import Groq

import config

load_dotenv()

EMBED_MODEL = SentenceTransformer("all-MiniLM-L6-v2")


def get_groq_client() -> Groq:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "No GROQ_API_KEY found. Set it in your .env file. "
            "Get a free key at https://console.groq.com"
        )
    return Groq(api_key=api_key)


def _generate_with_groq(question: str, temperature: float) -> str:
    client = get_groq_client()
    response = client.chat.completions.create(
        model=config.GROQ_MODEL,
        messages=[{"role": "user", "content": question}],
        temperature=temperature,
    )
    return response.choices[0].message.content


def _generate_with_ollama(question: str, temperature: float) -> str:
    # imported lazily so the ollama package is only required if this
    # provider is actually selected — Groq-only users don't need it installed
    import ollama

    client = ollama.Client(host=config.OLLAMA_HOST)
    response = client.chat(
        model=config.OLLAMA_MODEL,
        messages=[{"role": "user", "content": question}],
        options={"temperature": temperature},
    )
    return response["message"]["content"]


def split_sentences(text: str) -> list[str]:
    """Simple sentence splitter — regex-based, good enough for this purpose."""
    text = text.strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if s.strip()]


def generate_samples(question: str, n: int = 5, temperature: float = 0.9) -> list[str]:
    """
    Ask the same question n times with randomness on, return raw answers.
    Dispatches to Groq or Ollama based on config.LLM_PROVIDER — the rest
    of the pipeline (scoring, evidence, dashboard) doesn't need to know
    or care which one generated the text.
    """
    if config.LLM_PROVIDER == "ollama":
        generate_one = _generate_with_ollama
    elif config.LLM_PROVIDER == "groq":
        generate_one = _generate_with_groq
    else:
        raise RuntimeError(
            f"Unknown LLM_PROVIDER '{config.LLM_PROVIDER}' — expected 'groq' or 'ollama'."
        )

    return [generate_one(question, temperature) for _ in range(n)]


def score_sentence_agreement(anchor_sentence: str, other_answers: list[str]) -> float:
    """
    For one sentence from the 'main' answer, find its closest-meaning
    match inside each of the other regenerated answers, then average
    the similarity of those best matches.

    Returns 0 (total disagreement) to 1 (full agreement).
    """
    if not other_answers:
        return 1.0

    anchor_emb = EMBED_MODEL.encode([anchor_sentence])[0]

    best_matches = []
    for answer in other_answers:
        candidates = split_sentences(answer)
        if not candidates:
            best_matches.append(0.0)
            continue
        cand_embs = EMBED_MODEL.encode(candidates)
        sims = cand_embs @ anchor_emb / (
            np.linalg.norm(cand_embs, axis=1) * np.linalg.norm(anchor_emb) + 1e-8
        )
        best_matches.append(float(np.max(sims)))

    return float(np.mean(best_matches))


def label_from_score(score: float) -> str:
    """Shared thresholding used consistently across all modules."""
    if score >= 0.75:
        return "green"
    elif score >= 0.55:
        return "yellow"
    return "red"


def analyze_consistency(question: str, n_samples: int = 5) -> dict:
    """
    Full self-consistency pass: generate n samples, treat the first as
    the displayed answer, score each of its sentences against the other
    n-1. Returns everything trust_signals.py needs to merge with
    evidence scoring.
    """
    samples = generate_samples(question, n=n_samples)
    main_answer = samples[0]
    other_answers = samples[1:]
    sentences = split_sentences(main_answer)

    sentence_results = []
    for sentence in sentences:
        score = score_sentence_agreement(sentence, other_answers)
        sentence_results.append({
            "sentence": sentence,
            "consistency_score": round(score, 3),
            "consistency_label": label_from_score(score),
        })

    return {
        "main_answer": main_answer,
        "all_samples": samples,
        "sentence_results": sentence_results,
    }


if __name__ == "__main__":
    q = input("Ask a question: ")
    result = analyze_consistency(q)
    for r in result["sentence_results"]:
        print(f"[{r['consistency_label'].upper():6}] ({r['consistency_score']}) {r['sentence']}")