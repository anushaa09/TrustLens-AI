import { useState, useEffect } from "react";
import { analyzeQuestion, checkBackendHealth } from "./api";
import AnswerView from "./components/AnswerView";
import SignalPanel from "./components/SignalPanel";

export default function App() {
  const [question, setQuestion] = useState("");
  const [nSamples, setNSamples] = useState(5);
  const [useEvidence, setUseEvidence] = useState(true);

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendUp, setBackendUp] = useState(true);

  useEffect(() => {
    checkBackendHealth().then(setBackendUp);
  }, []);

  async function handleAnalyze() {
    if (!question.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await analyzeQuestion(question, nSamples, useEvidence);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !loading) handleAnalyze();
  }

  return (
    <div
      style={{
        maxWidth: "1000px",
        margin: "0 auto",
        padding: "32px 20px",
        fontFamily: "system-ui, -apple-system, sans-serif",
        color: "#1a1a1a",
      }}
    >
      <header style={{ marginBottom: "28px" }}>
        <h1 style={{ marginBottom: "4px" }}>🔍 TrustLens AI</h1>
        <hr/>
        <p style={{ color: "#666", margin: 0 }}>
          Helping you understand why an AI answer should or shouldn't be trusted.
        </p>
      </header>

      {!backendUp && (
        <div
          style={{
            backgroundColor: "#ffebee",
            border: "1px solid #ef9a9a",
            borderRadius: "6px",
            padding: "12px 16px",
            marginBottom: "20px",
            color: "#c62828",
          }}
        >
          Can't reach the backend. Make sure it's running (see README) and refresh.
        </div>
      )}

      <div
        style={{
          border: "1px solid #e0e0e0",
          borderRadius: "10px",
          padding: "20px",
          marginBottom: "24px",
          backgroundColor: "#fff",
        }}
      >
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question, e.g. Tell me about the Great Barrier Reef"
          style={{
            width: "100%",
            padding: "10px 14px",
            fontSize: "1rem",
            border: "1px solid #ccc",
            borderRadius: "6px",
            marginBottom: "12px",
            boxSizing: "border-box",
          }}
        />

        <div style={{ display: "flex", alignItems: "center", gap: "20px", marginBottom: "14px" }}>
          <label style={{ fontSize: "0.85em", display: "flex", alignItems: "center", gap: "6px" }}>
            Regenerations:
            <input
              type="range"
              min={3}
              max={8}
              value={nSamples}
              onChange={(e) => setNSamples(Number(e.target.value))}
            />
            {nSamples}
          </label>

          <label style={{ fontSize: "0.85em", display: "flex", alignItems: "center", gap: "6px" }}>
            <input
              type="checkbox"
              checked={useEvidence}
              onChange={(e) => setUseEvidence(e.target.checked)}
            />
            Check against real web evidence
          </label>
        </div>

        <button
          onClick={handleAnalyze}
          disabled={loading || !question.trim()}
          style={{
            padding: "10px 20px",
            fontSize: "1rem",
            fontWeight: 600,
            color: "#fff",
            backgroundColor: loading ? "#999" : "#1a56db",
            border: "none",
            borderRadius: "6px",
            cursor: loading ? "not-allowed" : "pointer",
          }}
        >
          {loading ? "Analyzing..." : "Analyze"}
        </button>
      </div>

      {error && (
        <div
          style={{
            backgroundColor: "#ffebee",
            border: "1px solid #ef9a9a",
            borderRadius: "6px",
            padding: "12px 16px",
            marginBottom: "20px",
            color: "#c62828",
          }}
        >
          {error}
        </div>
      )}

      {result && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 320px", gap: "24px" }}>
          <AnswerView sentenceAnalyses={result.sentence_analyses} />
          <SignalPanel trustSignals={result.trust_signals} />
        </div>
      )}
    </div>
  );
}