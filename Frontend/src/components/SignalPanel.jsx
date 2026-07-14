import { AlertTriangle } from "lucide-react";

const COLORS = {
  green: { text: "#1e7d32", bg: "#e8f5e9", bar: "#43a047" },
  yellow: { text: "#b58b00", bg: "#fff8e1", bar: "#fbc02d" },
  red: { text: "#c62828", bg: "#ffebee", bar: "#e53935" },
  unknown: { text: "#666666", bg: "#f0f0f0", bar: "#9e9e9e" },
};

const OVERALL_LABEL_COPY = {
  green: "Looks reliable",
  yellow: "Worth double-checking",
  red: "Low trust — verify independently",
  unknown: "Not enough signal",
};

/**
 * A single horizontal bar for one signal (consistency, evidence, source
 * quality, or citation coverage). `value` is 0-1 or null if not computed.
 */
function SignalBar({ label, value, description }) {
  const hasValue = value !== null && value !== undefined;
  const percent = hasValue ? Math.round(value * 100) : 0;
  const color = !hasValue
    ? COLORS.unknown
    : value >= 0.75
    ? COLORS.green
    : value >= 0.55
    ? COLORS.yellow
    : COLORS.red;

  return (
    <div style={{ marginBottom: "14px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.85em", marginBottom: "4px" }}>
        <span style={{ fontWeight: 600 }}>{label}</span>
        <span style={{ color: color.text }}>{hasValue ? `${percent}%` : "n/a"}</span>
      </div>
      <div style={{ height: "8px", backgroundColor: "#e0e0e0", borderRadius: "4px", overflow: "hidden" }}>
        <div
          style={{
            height: "100%",
            width: hasValue ? `${percent}%` : "0%",
            backgroundColor: color.bar,
            transition: "width 0.3s ease",
          }}
        />
      </div>
      {description && (
        <p style={{ fontSize: "0.75em", color: "#888", margin: "4px 0 0 0" }}>{description}</p>
      )}
    </div>
  );
}

/**
 * The dashboard's right-hand summary panel. Expects `trustSignals` to be
 * the TrustSignals object from the backend's AnalyzeResponse.
 *
 * Deliberately does NOT show one giant "Trust Score" — per the naming
 * decision made during design, that implies an objective measurement
 * this system can't actually make. Instead: separate labeled signals,
 * with an overall qualitative read the user can weigh for themselves.
 */
export default function SignalPanel({ trustSignals }) {
  if (!trustSignals) return null;

  const overallColor = COLORS[trustSignals.overall_label] || COLORS.unknown;

  return (
    <div
      style={{
        border: "1px solid #e0e0e0",
        borderRadius: "10px",
        padding: "20px",
        backgroundColor: "#fff",
      }}
    >
      <h3 style={{ marginTop: 0, marginBottom: "4px" }}>Trust Signals</h3>
      <p style={{ fontSize: "0.75em", color: "#999", marginTop: 0, marginBottom: "16px" }}>
        Separate signals, not a single trust score — you weigh them.
      </p>

      <div
        style={{
          backgroundColor: overallColor.bg,
          color: overallColor.text,
          padding: "10px 14px",
          borderRadius: "6px",
          fontWeight: 600,
          marginBottom: "20px",
        }}
      >
        {OVERALL_LABEL_COPY[trustSignals.overall_label] || "Unknown"}
      </div>

      {trustSignals.blind_spot_count > 0 && (
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "8px",
            backgroundColor: "#fff3e0",
            border: "1px solid #ffb74d",
            borderRadius: "6px",
            padding: "10px 14px",
            marginBottom: "20px",
            fontSize: "0.85em",
            color: "#8a5300",
          }}
        >
          <AlertTriangle size={16} style={{ flexShrink: 0 }} />
          <span>
            {trustSignals.blind_spot_count} sentence
            {trustSignals.blind_spot_count > 1 ? "s" : ""} flagged as a blind spot —
            confidently stated but not backed by evidence.
          </span>
        </div>
      )}

      <SignalBar
        label="Self-consistency"
        value={trustSignals.avg_consistency}
        description="How much the model agrees with itself across regenerations"
      />
      <SignalBar
        label="Evidence support"
        value={trustSignals.avg_evidence_support}
        description="How well retrieved web sources back up the claims"
      />
      <SignalBar
        label="Source quality"
        value={trustSignals.avg_source_quality}
        description="Average reputation of the sources that were retrieved"
      />
      <SignalBar
        label="Citation coverage"
        value={trustSignals.citation_coverage}
        description="% of factual claims that had any source retrieved at all"
      />
    </div>
  );
}