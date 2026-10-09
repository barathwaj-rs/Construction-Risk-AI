import { useState } from "react";
import { AlertCircle, Eraser, LoaderCircle, Search } from "lucide-react";

export default function ClauseInput({ onAnalyze, onClear, loading, error }) {
  const [clause, setClause] = useState("");

  return (
    <form className="clause-form panel" onSubmit={(event) => { event.preventDefault(); onAnalyze(clause); }}>
      <div className="panel-heading">
        <div><h3>Contract clause</h3><p>Paste the specific provision you want to assess.</p></div>
        <span className="input-privacy"><AlertCircle size={15} /> Clause-level input</span>
      </div>
      <label className="sr-only" htmlFor="clause-input">Contract clause text</label>
      <textarea
        id="clause-input"
        value={clause}
        onChange={(event) => setClause(event.target.value)}
        placeholder="Paste a construction contract clause here. Include the complete provision for a more useful assessment."
        className="clause-textarea"
        disabled={loading}
        aria-describedby="clause-meta clause-error"
      />
      <div className="input-meta" id="clause-meta">
        <span>{clause.length.toLocaleString()} characters</span>
        <span>Text is sent to the configured analysis API.</span>
      </div>
      {error && <div className="alert-message" id="clause-error" role="alert"><AlertCircle size={17} /><span>{error}</span></div>}
      <div className="form-actions">
        <button className="button-primary" type="submit" disabled={loading || !clause.trim()}>
          {loading ? <LoaderCircle size={17} className="spin" /> : <Search size={17} />}
          {loading ? "Analyzing clause" : "Analyze clause"}
        </button>
        <button className="button-secondary" type="button" disabled={loading || !clause} onClick={() => { setClause(""); onClear?.(); }}>
          <Eraser size={16} /> Clear
        </button>
      </div>
    </form>
  );
}