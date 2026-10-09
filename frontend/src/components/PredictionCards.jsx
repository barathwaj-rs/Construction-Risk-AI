import { useState } from "react";
import { AlertTriangle, Building2, Copy, FileText, ShieldAlert } from "lucide-react";

export default function PredictionCards({ prediction }) {
  const [copied, setCopied] = useState(false);
  const severity = String(prediction.severity ?? "Unknown");
  const severityTone = severity.toLowerCase().includes("high")
    ? "high"
    : severity.toLowerCase().includes("medium")
      ? "medium"
      : severity.toLowerCase().includes("low")
        ? "low"
        : "unknown";
  const cards = [
    { title: "Clause type", value: prediction.clauseType, icon: <FileText size={18} />, color: "blue" },
    { title: "Project dimension", value: prediction.projectDimension, icon: <Building2 size={18} />, color: "teal" },
    { title: "Risk type", value: prediction.riskType, icon: <AlertTriangle size={18} />, color: "amber" },
    { title: "Severity", value: severity, icon: <ShieldAlert size={18} />, severityTone },
  ];

  async function copySummary() {
    const summary = cards.map(({ title, value }) => `${title}: ${value ?? "Not classified"}`).join("\n");
    await navigator.clipboard.writeText(summary);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  return (
    <section className="section-block results-section">
      <div className="section-heading">
        <div><span className="section-kicker">MODEL OUTPUT</span><h3>Prediction summary</h3></div>
        <button className="text-action" onClick={copySummary} aria-label="Copy prediction summary"><Copy size={15} />{copied ? "Copied" : "Copy summary"}</button>
      </div>
      <div className="prediction-grid">
        {cards.map((card) => (
          <article className={`prediction-card${card.severityTone ? ` severity-${card.severityTone}` : ""}`} key={card.title}>
            <div className={`prediction-icon tone-${card.color ?? card.severityTone}`}>{card.icon}</div>
            <span className="prediction-label">{card.title}</span>
            {card.severityTone ? (
              <span className={`severity-badge severity-badge-${card.severityTone}`}><span className="severity-dot" />{card.value}</span>
            ) : <strong className="prediction-value">{card.value || "Not classified"}</strong>}
          </article>
        ))}
      </div>
    </section>
  );
}