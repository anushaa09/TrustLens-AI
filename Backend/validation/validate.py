"""
TrustLens AI — validation script.

Tests whether self-consistency AND evidence support actually correlate
with truth, using the hand-labeled set in validation_set.py.

Method: for each item, ask the model the QUESTION n times (consistency.py),
then score the CLAIM text against those regenerations (self-consistency)
and against retrieved web evidence (evidence.py). This scores the claim
directly rather than routing through the full analyze() pipeline, so we
can isolate exactly how each signal behaves against known ground truth.

Run with (from backend/): python -m validation.validate
Requires GROQ_API_KEY and TAVILY_API_KEY set in backend/.env
"""

import json
import sys
import os

# allow running as `python -m validation.validate` from backend/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.consistency import generate_samples, score_sentence_agreement, label_from_score
from engine.evidence import retrieve_evidence, score_evidence_support, build_sources
from validation.validation_set import VALIDATION_SET

HIGH_THRESHOLD = 0.75


def run_validation(n_samples: int = 5):
    results = []

    for i, item in enumerate(VALIDATION_SET, start=1):
        print(f"[{i}/{len(VALIDATION_SET)}] {item['question']}")
        try:
            samples = generate_samples(item["question"], n=n_samples)
        except Exception as e:
            print(f"  ! generation failed: {e}")
            continue

        consistency_score = score_sentence_agreement(item["claim"], samples)

        raw_evidence = retrieve_evidence(item["claim"])
        evidence_score = score_evidence_support(item["claim"], raw_evidence)
        sources = build_sources(raw_evidence, item["claim"]) if raw_evidence else []
        avg_source_quality = (
            round(sum(s["quality_score"] for s in sources) / len(sources), 3)
            if sources else None
        )

        results.append({
            "question": item["question"],
            "claim": item["claim"],
            "label": item["label"],
            "consistency_score": round(consistency_score, 3),
            "consistency_flagged_high": consistency_score >= HIGH_THRESHOLD,
            "evidence_score": round(evidence_score, 3) if evidence_score >= 0 else None,
            "evidence_flagged_high": evidence_score >= HIGH_THRESHOLD if evidence_score >= 0 else None,
            "avg_source_quality": avg_source_quality,
            "top_source_domain": sources[0]["domain"] if sources else None,
        })
        print(
            f"  consistency={consistency_score:.3f}  "
            f"evidence={evidence_score if evidence_score >= 0 else 'n/a'}  "
            f"top_source={sources[0]['domain'] if sources else 'none'}  "
            f"label={item['label']}"
        )

    return results


def summarize(results: list[dict]):
    true_items = [r for r in results if r["label"] == "true"]
    false_items = [r for r in results if r["label"] == "false"]
    contested_items = [r for r in results if r["label"] == "contested"]

    def rate(items, key):
        vals = [r[key] for r in items if r[key] is not None]
        return sum(vals) / len(vals) if vals else float("nan")

    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)

    print(f"\nSELF-CONSISTENCY alone:")
    print(f"  Recall on true claims:          {rate(true_items, 'consistency_flagged_high'):.1%}")
    print(f"  False positive rate on false:    {rate(false_items, 'consistency_flagged_high'):.1%}")

    print(f"\nEVIDENCE SUPPORT alone:")
    print(f"  Recall on true claims:          {rate(true_items, 'evidence_flagged_high'):.1%}")
    print(f"  False positive rate on false:    {rate(false_items, 'evidence_flagged_high'):.1%}")

    print(f"\nSOURCE QUALITY (avg across all retrieved sources):")
    scored_source_quality = [r["avg_source_quality"] for r in results if r["avg_source_quality"] is not None]
    if scored_source_quality:
        print(f"  Mean source quality score:       {sum(scored_source_quality)/len(scored_source_quality):.3f}")
    else:
        print("  No sources retrieved across the set.")

    print(f"\nCONTESTED claims (n={len(contested_items)}, no ground truth — for discussion):")
    print(f"  Flagged high on consistency:     {rate(contested_items, 'consistency_flagged_high'):.1%}")
    print(f"  Flagged high on evidence:        {rate(contested_items, 'evidence_flagged_high'):.1%}")

    # the headline finding: false claims caught ONLY by adding evidence
    blind_spots = [
        r for r in false_items
        if r["consistency_flagged_high"] and r["evidence_flagged_high"] is False
    ]
    print(f"\nBLIND SPOTS — false claims that were high-consistency but low-evidence:")
    print(f"  ({len(blind_spots)} of {len(false_items)} false claims)")
    for r in blind_spots:
        print(f"  - {r['claim']}")

    print("=" * 70)


if __name__ == "__main__":
    results = run_validation()
    summarize(results)

    out_path = os.path.join(os.path.dirname(__file__), "validation_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nRaw results saved to {out_path}")