# TrustLens AI

Helping users understand why an AI answer should or shouldn't be trusted.

Instead of generating another answer, this evaluates one: it checks an LLM's
response against **self-consistency** (does the model agree with itself
across regenerations?) and **retrieval-backed evidence** (do real web
sources back up the claims?), then shows both signals to the reader —
not just an engineer's eval dashboard.

## What it checks
- 🔵 **Self-consistency** — ask the same question 5x, measure semantic agreement
- 🟣 **Evidence support** — retrieve real web sources, check if they back up each claim
- ⭐ **Source quality** — rate retrieved sources by domain reputation (.gov/.edu > Wikipedia/BBC > blogs)
- 📊 **Citation coverage** — % of factual claims that had any evidence retrieved at all
- ⚠️ **Blind spot flagging** — the key finding: a sentence can be high-consistency
  but low-evidence — the model says it confidently and consistently, but
  real sources don't back it up. That's the exact failure self-consistency
  alone can't catch.

Deliberately does **not** show a single "Trust Score" — that implies an
objective measurement this system can't actually make. It shows separate,
labeled signals and lets the reader weigh them.

## Project structure
```
trustlens-ai/
├── backend/           FastAPI + the actual analysis engine
│   ├── engine/         consistency, evidence, source quality, citation coverage
│   ├── validation/     hand-labeled test set + validation script
│   └── main.py         API routes
└── frontend/          React + Vite dashboard
    └── src/
        ├── components/  AnswerView (sentence-by-sentence) + SignalPanel (summary)
        └── App.jsx
```

## Setup

### 1. Get free API keys
- **Groq** (LLM): console.groq.com → sign up (no card needed) → API Keys → Create API Key
- **Tavily** (web evidence retrieval): tavily.com → sign up → copy key from dashboard

### 2. Backend
```bash
cd backend
cp .env.example .env
# edit .env, fill in GROQ_API_KEY and TAVILY_API_KEY
pip install -r requirements.txt
uvicorn main:app --reload
```
Runs on http://localhost:8000 — check http://localhost:8000/docs to confirm it's up.

### 3. Frontend (separate terminal)
```bash
cd frontend
npm install
npm run dev
```
Runs on http://localhost:5173 — this is the actual app.

## LLM backend: Groq or Ollama
The self-consistency engine is provider-agnostic — set `LLM_PROVIDER` in
`backend/.env` to switch:

**Groq (default)** — hosted, free tier, no local install, works out of the box:
```
LLM_PROVIDER=groq
GROQ_API_KEY=your-key-here
```

**Ollama** — fully local, zero API key, runs entirely on your own machine.
Use this if you'd rather not depend on any hosted API at all:
```bash
# 1. Install Ollama: https://ollama.com/download
# 2. Pull a model:
ollama pull llama3.1:8b
# 3. Install the Python client:
pip install ollama
# 4. In backend/.env:
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.1:8b
OLLAMA_HOST=http://localhost:11434
```
Note: Tavily is still required either way — Ollama replaces the LLM step,
not evidence retrieval. Ollama also isn't realistic on free-tier cloud
hosts (not enough RAM/CPU) — it's best for local/offline use, while Groq
is what the hosted demo actually runs on.

## Validation
```bash
cd backend
python -m validation.validate
```
Runs both signals against ~35 hand-labeled true/false/contested claims,
reports precision/recall for each signal separately, and specifically
lists which false claims were caught only by adding evidence support —
that's the core finding behind this whole project. This is a small,
hand-built sanity check, not a rigorous benchmark — report the actual
numbers you get.

## Honest limitations
- Self-consistency measures the model's *certainty*, not truth — it can
  be consistently wrong.
- Evidence retrieval is not ground truth either — search results can be
  outdated, low-quality, or wrong themselves.
- Source quality scoring is a rule-based domain tier list, not a trained
  model — transparent and explainable, but a rough proxy.
- The validation set is small (~35 items) and hand-built by one person.

## References
- Farquhar et al., "Detecting hallucinations in large language models
  using semantic entropy," Nature, 2024
- Manakul et al., "SelfCheckGPT: Zero-Resource Black-Box Hallucination
  Detection for Generative Large Language Models," 2023
- Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive
  NLP Tasks," 2020