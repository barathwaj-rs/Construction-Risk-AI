import { useEffect, useState } from "react";
import {
  FileSearch,
  FileText,
  LayoutDashboard,
  Menu,
  Moon,
  ShieldCheck,
  Sun,
  X,
} from "lucide-react";

import Home from "./pages/Home";
import ClauseInput from "./components/ClauseInput";
import PredictionCards from "./components/PredictionCards";
import AnalysisPanel from "./components/AnalysisPanel";
import LoadingSpinner from "./components/LoadingSpinner";
import Chatbot from "./pages/Chatbot";
import { analyzeClause } from "./services/api";

const navigation = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "analyzer", label: "Risk Analyzer", icon: FileSearch },
  { id: "chat", label: "Contract Chat", icon: FileText },
];

const pageDetails = {
  overview: {
    title: "Overview",
    description: "A clear view of your contract intelligence workspace.",
  },
  analyzer: {
    title: "Risk Analyzer",
    description: "Classify a clause and review its risk assessment.",
  },
  chat: {
    title: "Contract Chat",
    description: "Ask questions about an indexed construction contract.",
  },
};

export default function App() {
  const [page, setPage] = useState("overview");
  const [menuOpen, setMenuOpen] = useState(false);
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || "light");
  const [prediction, setPrediction] = useState(null);
  const [analysis, setAnalysis] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.querySelector('meta[name="theme-color"]')?.setAttribute(
      "content",
      theme === "dark" ? "#101b2d" : "#f4f6f9",
    );
    try {
      localStorage.setItem("construction-risk-ai-theme", theme);
    } catch {
      // The selected theme remains active for this page even when storage is blocked.
    }
  }, [theme]);

  async function analyze(clause) {
    if (!clause.trim()) {
      setError("Enter a contract clause before starting the analysis.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      const response = await analyzeClause(clause);
      const data = response.data;
      setPrediction({
        clauseType: data.clause_type,
        projectDimension: data.project_dimension,
        riskType: data.risk_type,
        severity: data.severity,
      });
      setAnalysis(data.analysis ?? "");
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || "The analysis could not be completed. Check that the API is running and try again.");
    } finally {
      setLoading(false);
    }
  }

  function navigateTo(nextPage) {
    setPage(nextPage);
    setMenuOpen(false);
  }

  function clearAnalysis() {
    setPrediction(null);
    setAnalysis("");
    setError("");
  }

  const currentPage = pageDetails[page] ?? pageDetails.overview;

  return (
    <div className="app-shell">
      {menuOpen && <button className="mobile-scrim" aria-label="Close navigation" onClick={() => setMenuOpen(false)} />}
      <aside className={`app-sidebar${menuOpen ? " is-open" : ""}`}>
        <div className="brand-lockup">
          <button className="brand-action" onClick={() => navigateTo("overview")}>
            <span className="brand-mark"><ShieldCheck size={21} strokeWidth={2.2} /></span>
            <span className="brand-copy"><strong>Construction Risk AI</strong><small>CONTRACT INTELLIGENCE</small></span>
          </button>
          <button className="sidebar-close icon-button" aria-label="Close navigation" onClick={() => setMenuOpen(false)}><X size={18} /></button>
        </div>

        <nav className="sidebar-navigation" aria-label="Main navigation">
          <p className="nav-caption">WORKSPACE</p>
          {navigation.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item${page === id ? " is-active" : ""}`} aria-current={page === id ? "page" : undefined} onClick={() => navigateTo(id)}>
              <Icon size={18} strokeWidth={1.9} /><span>{label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className="footer-mark"><ShieldCheck size={15} /></span>
          <span><strong>Risk intelligence</strong><small>Built for complex projects</small></span>
        </div>
      </aside>

      <div className="workspace-column">
        <header className="workspace-header">
          <button className="mobile-menu icon-button" aria-label="Open navigation" onClick={() => setMenuOpen(true)}><Menu size={20} /></button>
          <div className="header-titles">
            <p className="header-eyebrow">CONSTRUCTION RISK AI</p>
            <h1>{currentPage.title}</h1>
          </div>
          <div className="header-context">{currentPage.description}</div>
          <button
            className="theme-toggle"
            type="button"
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
            aria-pressed={theme === "dark"}
            title={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
            onClick={() => setTheme((current) => current === "dark" ? "light" : "dark")}
          >
            {theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
            <span>{theme === "dark" ? "Light" : "Dark"}</span>
          </button>
        </header>

        <main className="workspace-main">
          <section className={page === "overview" ? "page-view" : "page-view is-hidden"} aria-hidden={page !== "overview"}>
            <Home onNavigate={navigateTo} />
          </section>
          <section className={page === "analyzer" ? "page-view" : "page-view is-hidden"} aria-hidden={page !== "analyzer"}>
            <div className="page-intro">
              <span className="section-kicker">CLAUSE ASSESSMENT</span>
              <h2>Understand the risk in your contract language.</h2>
              <p>Submit an individual clause to review its predicted classifications and AI-generated assessment.</p>
            </div>
            <ClauseInput onAnalyze={analyze} onClear={clearAnalysis} loading={loading} error={error} />
            {loading && <LoadingSpinner />}
            {!loading && prediction && <PredictionCards prediction={prediction} />}
            {!loading && analysis && <AnalysisPanel analysis={analysis} />}
          </section>
          <section className={page === "chat" ? "page-view" : "page-view is-hidden"} aria-hidden={page !== "chat"}>
            <Chatbot />
          </section>
        </main>
      </div>
    </div>
  );

}