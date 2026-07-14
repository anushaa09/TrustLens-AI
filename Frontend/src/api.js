/**
 * TrustLens AI — API client.
 *
 * A thin wrapper around the FastAPI backend's /analyze endpoint.
 * Every component imports from here instead of calling axios/fetch
 * directly — if the backend URL or error handling ever changes,
 * there's exactly one place to update it.
 */

import axios from "axios";

// During local dev, Vite proxies /api to the FastAPI server (see
// vite.config.js). Once deployed, set VITE_API_URL as an env var
// pointing to your Render backend URL, e.g.:
//   VITE_API_URL=https://trustlens-api.onrender.com
const BASE_URL = import.meta.env.VITE_API_URL || "/api";

const client = axios.create({
  baseURL: BASE_URL,
  timeout: 180000, // 3 minutes: 5 regenerations + a web search per factual sentence adds up
});

/**
 * Calls POST /analyze with a question, returns the full trust-signals
 * breakdown matching the backend's AnalyzeResponse schema.
 *
 * @param {string} question
 * @param {number} nSamples - how many regenerations to compare (3-8)
 * @param {boolean} useEvidence - whether to run web evidence retrieval
 * @returns {Promise<object>} AnalyzeResponse shape from schemas.py
 */
export async function analyzeQuestion(question, nSamples = 5, useEvidence = true) {
  try {
    const response = await client.post("/analyze", {
      question,
      n_samples: nSamples,
      use_evidence: useEvidence,
    });
    return response.data;
  } catch (error) {
    // Normalize error shape so components don't need to know whether
    // this was a network failure, a 500, or a validation error.
    if (error.response) {
      // backend responded with an error status (4xx/5xx)
      throw new Error(error.response.data?.detail || "Analysis failed on the server.");
    } else if (error.request) {
      // request was sent but no response came back
      throw new Error("Couldn't reach the backend. Is it running?");
    } else {
      throw new Error(error.message);
    }
  }
}

/**
 * Simple health check, useful for showing a "backend offline" banner
 * in the UI instead of letting every request fail confusingly.
 */
export async function checkBackendHealth() {
  try {
    await client.get("/health");
    return true;
  } catch {
    return false;
  }
}