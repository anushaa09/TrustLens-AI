import { useState } from "react";
import { AlertTriangle, ChevronDown, ChevronRight, ExternalLink } from "lucide-react";

// Shared color mapping so consistency and evidence labels render identically
// across the whole app — if you tune these later, this is the one place.
const COLORS = {
  green: { text: "#1e7d32", bg: "#e8f5e9", icon: "🟢" },
  yellow: { text: "#b58b00", bg: "#fff8e1", icon: "🟡" },
  red: { text: "#c62828", bg: "#ffebee", icon: "🔴" },
  unknown: { text: "#666666", bg: "#f0f0f0", icon: "⚪" },
};

/**
 * One row: a single sentence from the AI's answer, with its
 * consistency + evidence labels, an expandable detail panel showing
 * retrieved sources, and a blind-spot warning when it applies.
 */
function SentenceRow({ analysis }) {
  const [expanded, setExpanded] = useState(false);

  const consistencyColor = COLORS[analysis.consistency_label] || COLORS.unknown;
  const evidenceColor = COLORS[analysis.evidence_label] || COLORS.unknown;
  const borderColor = analysis.flag_blind_spot ? COLORS.red.text : consistencyColor.text;

  const hasDetails = analysis.sources?.length > 0 || analysis.is_factual_claim;

  return (
    <div style={{ marginBottom: "10px" }}>
      <div
        style={{
          backgroundColor: consistencyColor.bg,
          borderLeft: `4px solid ${borderColor}`,
          borderRadius: "6px",
          padding: "10px 14px",
          cursor: hasDetails ? "pointer" : "default",
        }}
        onClick={() => hasDetails && setExpanded(!expanded)}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "12px" }}>
          <p style={{ margin: 0, flex: 1, color: "#111" }}>{analysis.sentence}</p>
          {hasDetails && (
            <span style={{ flexShrink: 0, color: "#666" }}>
              {expanded ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
            </span>
          )}
        </div>

        <div style={{ marginTop: "6px", fontSize: "0.8em", color: "#444", display: "flex", gap: "16px" }}>
          <span>
            {consistencyColor.icon} self-consistency: {analysis.consistency_score}
          </span>
          {analysis.evidence_score !== null && (
            <span>
              {evidenceColor.icon} evidence support: {analysis.evidence_score}
            </span>
          )}
        </div>
      </div>

      {analysis.flag_blind_spot && (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "8px",
            backgroundColor: "#fff3e0",
            border: "1px solid #ffb74d",
            borderRadius: "4px",
            padding: "8px 12px",
            marginTop: "4px",
            fontSize: "0.85em",
            color: "#8a5300",
          }}
        >
          <AlertTriangle size={16} style={{ flexShrink: 0 }} />
          <span>
            Blind spot: the model says this consistently across regenerations,
            but retrieved evidence doesn't back it up.
          </span>
        </div>
      )}

      {expanded && (
        <div
          style={{
            marginTop: "4px",
            padding: "10px 14px",
            backgroundColor: "#fafafa",
            border: "1px solid #e0e0e0",
            borderRadius: "6px",
            fontSize: "0.85em",
          }}
        >
          {analysis.sources?.length > 0 ? (
            <>
              <p style={{ fontWeight: 600, marginBottom: "6px" }}>Retrieved sources:</p>
              {analysis.sources.map((src, i) => (
                <div key={i} style={{ marginBottom: "8px" }}>
                  <a
                    href={src.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ display: "flex", alignItems: "center", gap: "4px", color: "#1a56db" }}
                  >
                    {src.title || src.domain} <ExternalLink size={12} />
                  </a>
                  <div style={{ color: "#888" }}>
                    {"★".repeat(src.quality_stars)}
                    {"☆".repeat(5 - src.quality_stars)} &nbsp; {src.domain}
                  </div>
                  <p style={{ margin: "4px 0 0 0", color: "#555" }}>{src.snippet}</p>
                </div>
              ))}
            </>
          ) : (
            <p style={{ color: "#888", margin: 0 }}>
              {analysis.is_factual_claim
                ? "No evidence retrieved for this claim."
                : "Not treated as a factual claim — not checked against evidence."}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

/**
 * Renders the full AI answer as a list of color-coded, expandable
 * sentence rows. Expects `sentenceAnalyses` to be the array from the
 * backend's AnalyzeResponse.sentence_analyses.
 */
export default function AnswerView({ sentenceAnalyses }) {
  if (!sentenceAnalyses || sentenceAnalyses.length === 0) {
    return <p style={{ color: "#888" }}>No answer to display yet.</p>;
  }

  return (
    <div>
      <h3 style={{ marginBottom: "12px" }}>Answer, checked two ways</h3>
      {sentenceAnalyses.map((analysis, i) => (
        <SentenceRow key={i} analysis={analysis} />
      ))}
    </div>
  );
}