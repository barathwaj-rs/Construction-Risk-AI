import ReactMarkdown from "react-markdown";
import { useState } from "react";
import { Check, Copy, Lightbulb, Sparkles } from "lucide-react";

function separateRecommendations(analysis) {
  const heading = /(?:^|\n)(?:#{1,4}\s*)?(?:\*\*)?(?:\d+\.\s*)?(?:(?:risk\s+)?mitigation(?:\s+(?:recommendations?|strategies))?|recommendations?(?:\s+for\s+improving\s+the\s+clause)?|recommended\s+actions?)(?:\*\*)?\s*:?\s*(?:\*\*)?\s*(?:\n|$)/i;
  const match = heading.exec(analysis);

  if (!match) return { explanation: analysis, recommendations: "" };

  const start = match.index + match[0].length;
  return {
    explanation: analysis.slice(0, match.index).trim(),
    recommendations: analysis.slice(start).trim(),
  };
}

export default function AnalysisPanel({ analysis }) {
  const [copied, setCopied] = useState(false);
  const { explanation, recommendations } = separateRecommendations(analysis);

  async function copyAnalysis() {
    await navigator.clipboard.writeText(analysis);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  return (
    <section className="section-block analysis-section">
      <div className="section-heading">
        <div><span className="section-kicker">GENERATED ASSESSMENT</span><h3>AI risk analysis</h3></div>
        <button className="text-action" onClick={copyAnalysis} aria-label="Copy full AI analysis">
          {copied ? <Check size={15} /> : <Copy size={15} />}{copied ? "Copied" : "Copy analysis"}
        </button>
      </div>
      <article className="analysis-panel panel">
        <div className="analysis-subhead"><Sparkles size={17} /><h4>Explanation</h4></div>
        <div className="markdown-content"><ReactMarkdown>{explanation || analysis}</ReactMarkdown></div>
      </article>
      <article className="recommendation-panel">
        <div className="analysis-subhead"><Lightbulb size={17} /><h4>Mitigation recommendations</h4></div>
        {recommendations ? (
          <div className="markdown-content"><ReactMarkdown>{recommendations}</ReactMarkdown></div>
        ) : (
          <p className="recommendation-note">The model response did not include a separate recommendations section.</p>
        )}
      </article>
    </section>
  );
}