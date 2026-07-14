"""
TrustLens AI — shared data schemas.

Every other module (consistency, evidence, source_quality, trust_signals,
main.py routes) imports from here. Keeping these in one place means the
API contract and the internal pipeline shape stay in sync automatically.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal

Label = Literal["green", "yellow", "red", "unknown"]


class AnalyzeRequest(BaseModel):
    """What the frontend sends when the user clicks 'Analyze'."""
    question: str = Field(..., min_length=1, description="The user's question")
    n_samples: int = Field(default=5, ge=3, le=8, description="Regenerations to compare")
    use_evidence: bool = Field(default=True, description="Whether to run web evidence retrieval")


class Source(BaseModel):
    """A single retrieved evidence source."""
    title: str
    url: str
    snippet: str
    domain: str
    quality_score: float = Field(..., ge=0, le=1, description="0-1 source reputation score")
    quality_stars: int = Field(..., ge=1, le=5, description="1-5 star rating for display")


class SentenceAnalysis(BaseModel):
    """Everything computed for a single sentence of the AI's answer."""
    sentence: str
    consistency_score: float = Field(..., ge=0, le=1)
    consistency_label: Label
    evidence_score: Optional[float] = Field(None, ge=0, le=1)
    evidence_label: Label
    sources: list[Source] = []
    is_factual_claim: bool = Field(
        default=True,
        description="Whether this sentence is even the kind of statement "
                     "citation coverage should count (vs. filler/opinion/greeting)",
    )
    flag_blind_spot: bool = Field(
        default=False,
        description="High self-consistency but low evidence support — "
                     "the model's key failure mode this project targets",
    )


class TrustSignals(BaseModel):
    """The aggregated, sentence-independent summary shown in the dashboard."""
    avg_consistency: float = Field(..., ge=0, le=1)
    avg_evidence_support: Optional[float] = Field(None, ge=0, le=1)
    avg_source_quality: Optional[float] = Field(None, ge=0, le=1)
    citation_coverage: float = Field(
        ..., ge=0, le=1,
        description="% of factual-claim sentences that had at least one source retrieved",
    )
    blind_spot_count: int = Field(..., ge=0)
    overall_label: Label


class AnalyzeResponse(BaseModel):
    """What the backend returns to the frontend for one analysis run."""
    question: str
    main_answer: str
    sentence_analyses: list[SentenceAnalysis]
    trust_signals: TrustSignals