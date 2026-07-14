"""
TrustLens AI — trust signals aggregator.

This is the only module that imports from all the others. Its job:
run consistency + evidence + source quality + citation coverage, merge
them per sentence, flag the key "blind spot" case, and roll everything
up into the summary numbers the dashboard's right-hand panel shows.

Nothing here computes a single opaque "Trust Score". Per the naming
decision made earlier, this returns separate labeled signals and lets
the user weigh them — a "Trust Score" implies an objective measurement
of trustworthiness this system can't actually make.
"""

from engine.consistency import analyze_consistency, label_from_score
from engine.evidence import retrieve_evidence, score_evidence_support, build_sources
from engine.citation_coverage import compute_citation_coverage, is_factual_claim


def analyze(question: str, n_samples: int = 5, use_evidence: bool = True) -> dict:
    """
    Full pipeline. Returns a dict matching the shape of AnalyzeResponse
    in schemas.py:
        {question, main_answer, sentence_analyses, trust_signals}
    """
    consistency_result = analyze_consistency(question, n_samples=n_samples)
    main_answer = consistency_result["main_answer"]
    all_samples = consistency_result["all_samples"]

    sentence_analyses = []
    for item in consistency_result["sentence_results"]:
        sentence = item["sentence"]
        factual = is_factual_claim(sentence)

        evidence_score = None
        evidence_label = "unknown"
        sources = []
        flag_blind_spot = False

        # Only bother retrieving evidence for sentences that are actually
        # factual claims — no point searching the web for "Great question!"
        if use_evidence and factual:
            raw_evidence = retrieve_evidence(sentence)
            raw_score = score_evidence_support(sentence, raw_evidence)
            if raw_score >= 0:
                evidence_score = round(raw_score, 3)
                evidence_label = label_from_score(raw_score)
                sources = build_sources(raw_evidence, sentence)
                flag_blind_spot = (
                    item["consistency_label"] == "green" and evidence_label == "red"
                )

        sentence_analyses.append({
            "sentence": sentence,
            "consistency_score": item["consistency_score"],
            "consistency_label": item["consistency_label"],
            "evidence_score": evidence_score,
            "evidence_label": evidence_label,
            "sources": sources,
            "is_factual_claim": factual,
            "flag_blind_spot": flag_blind_spot,
        })

    trust_signals = _summarize(sentence_analyses)

    return {
        "question": question,
        "main_answer": main_answer,
        "sentence_analyses": sentence_analyses,
        "trust_signals": trust_signals,
        "_all_samples": all_samples,  # kept for debugging/UI "show raw attempts", not in schema
    }


def _summarize(sentence_analyses: list[dict]) -> dict:
    """Roll per-sentence results up into the dashboard's summary panel."""
    if not sentence_analyses:
        return {
            "avg_consistency": 0.0,
            "avg_evidence_support": None,
            "avg_source_quality": None,
            "citation_coverage": 0.0,
            "blind_spot_count": 0,
            "overall_label": "unknown",
        }

    avg_consistency = round(
        sum(s["consistency_score"] for s in sentence_analyses) / len(sentence_analyses), 3
    )

    evidence_scores = [s["evidence_score"] for s in sentence_analyses if s["evidence_score"] is not None]
    avg_evidence = round(sum(evidence_scores) / len(evidence_scores), 3) if evidence_scores else None

    all_source_qualities = [
        src["quality_score"] for s in sentence_analyses for src in s["sources"]
    ]
    avg_source_quality = (
        round(sum(all_source_qualities) / len(all_source_qualities), 3)
        if all_source_qualities else None
    )

    coverage_result = compute_citation_coverage(sentence_analyses)
    coverage = coverage_result["coverage"] or 0.0

    blind_spot_count = sum(1 for s in sentence_analyses if s["flag_blind_spot"])

    # overall label: weight consistency and evidence roughly evenly when
    # both exist; fall back to consistency alone if evidence wasn't checked
    if avg_evidence is not None:
        combined = (avg_consistency + avg_evidence) / 2
    else:
        combined = avg_consistency
    overall_label = label_from_score(combined)
    # any blind spot detected downgrades the overall label by one notch,
    # regardless of the averaged score — a hidden confident error matters
    # more than the average suggests
    if blind_spot_count > 0 and overall_label == "green":
        overall_label = "yellow"

    return {
        "avg_consistency": avg_consistency,
        "avg_evidence_support": avg_evidence,
        "avg_source_quality": avg_source_quality,
        "citation_coverage": round(coverage, 3),
        "blind_spot_count": blind_spot_count,
        "overall_label": overall_label,
    }


if __name__ == "__main__":
    q = input("Ask a question: ")
    result = analyze(q)
    print(f"\nOverall: {result['trust_signals']}\n")
    for s in result["sentence_analyses"]:
        flag = "  <-- BLIND SPOT" if s["flag_blind_spot"] else ""
        print(
            f"[consistency={s['consistency_label']:6} evidence={s['evidence_label']:7}] "
            f"{s['sentence']}{flag}"
        )