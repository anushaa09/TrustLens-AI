"""
TrustLens AI — centralized configuration.

Keeping thresholds and tunable numbers here (instead of scattered as
magic numbers across consistency.py, evidence.py, etc.) means when
validation.py tells you the 0.75/0.55 cutoffs are wrong, you change
them in exactly one place.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --- API keys (fail loudly at startup if missing, not mid-request) ---
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")


def validate_config():
    """Call this once at startup (e.g. in main.py) to fail fast with a
    clear message instead of a confusing error on the first request."""
    missing = []
    if LLM_PROVIDER == "groq" and not GROQ_API_KEY:
        missing.append("GROQ_API_KEY (get one free at https://console.groq.com)")
    if not TAVILY_API_KEY:
        missing.append("TAVILY_API_KEY (get one free at https://tavily.com)")
    if missing:
        raise RuntimeError(
            "Missing required API keys in your .env file:\n  - "
            + "\n  - ".join(missing)
        )


# --- Models ---
# LLM_PROVIDER switches which backend generates answers:
#   "groq"   -> hosted, free tier, no local install, works on deployed hosts
#   "ollama" -> fully local, zero API key, but needs Ollama installed and
#               running (ollama pull llama3.1:8b) — best for local/offline use,
#               not realistic on free-tier cloud hosts (not enough RAM/CPU)
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "groq")  # "groq" or "ollama"

GROQ_MODEL = "llama-3.1-8b-instant"
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"    # local, free, ~90MB download, same either way

# --- Self-consistency ---
DEFAULT_N_SAMPLES = 5          # how many times to regenerate the answer
GENERATION_TEMPERATURE = 0.9   # higher = more variation between samples

# --- Scoring thresholds (shared by consistency.py and evidence.py) ---
# These came from initial judgment calls, not the validation set yet.
# Once validation.py has been run, revisit these based on the actual
# precision/recall tradeoffs it reports — don't just trust these defaults.
GREEN_THRESHOLD = 0.75
YELLOW_THRESHOLD = 0.55

# --- Evidence retrieval ---
MAX_EVIDENCE_RESULTS = 4        # how many web results to fetch per sentence
MAX_SOURCES_SHOWN = 3           # how many top sources to show per sentence in the UI

# --- Citation coverage ---
MIN_SENTENCE_LENGTH_FOR_CLAIM = 8  # characters; shorter = likely not a real claim