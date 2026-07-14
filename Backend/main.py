"""
TrustLens AI — FastAPI backend.

Run with: uvicorn main:app --reload
Docs auto-generated at: http://localhost:8000/docs

This is intentionally thin — all real logic lives in engine/. This file
just validates requests, calls trust_signals.analyze(), and shapes the
response to match schemas.AnalyzeResponse.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas import AnalyzeRequest, AnalyzeResponse
from engine.trust_signals import analyze

app = FastAPI(
    title="TrustLens AI",
    description="Evaluates LLM answers using self-consistency, retrieval-backed "
                "evidence, source quality, and citation coverage — instead of "
                "generating another answer, it explains how much to trust this one.",
    version="0.1.0",
)

# Allow the Vite dev server (and, once deployed, your Vercel frontend
# domain) to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",       # Vite dev server default
        "http://localhost:3000",       # fallback if you use a different port
        # add your deployed frontend URL here once you deploy, e.g.:
        # "https://trustlens-ai.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "service": "TrustLens AI backend"}


@app.get("/health")
def health():
    """Simple liveness check — useful once this is deployed on Render."""
    return {"status": "healthy"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_question(request: AnalyzeRequest):
    """
    Main endpoint. Takes a question, returns the full trust-signals
    breakdown: sentence-by-sentence consistency + evidence + sources,
    plus the aggregated summary panel.
    """
    try:
        result = analyze(
            question=request.question,
            n_samples=request.n_samples,
            use_evidence=request.use_evidence,
        )
    except RuntimeError as e:
        # missing API keys, etc. — a config problem, not a user error
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Analysis failed: {e}")

    # drop the internal-only debug field before returning
    result.pop("_all_samples", None)

    return AnalyzeResponse(**result)