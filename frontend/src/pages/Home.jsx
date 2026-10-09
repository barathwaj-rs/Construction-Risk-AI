import { useEffect, useState } from "react";
import {
	ArrowRight,
	FileSearch,
	FileText,
} from "lucide-react";

import { checkApiStatus } from "../services/api";

export default function Home({ onNavigate }) {
	const [apiStatus, setApiStatus] = useState("checking");

	useEffect(() => {
		let active = true;

		checkApiStatus()
			.then(() => {
				if (active) setApiStatus("connected");
			})
			.catch(() => {
				if (active) setApiStatus("offline");
			});

		return () => {
			active = false;
		};
	}, []);

	return (
		<div className="overview-page">
			<section className="welcome-band">
				<div>
					<span className="section-kicker">PROJECT INTELLIGENCE</span>
					<h2>Contract risk, made clearer.</h2>
					<p>Review clause-level exposure or explore an indexed construction contract.</p>
				</div>
				<div className={`connection-indicator is-${apiStatus}`} role="status">
					<span className="connection-dot" />
					<span>{apiStatus === "checking" ? "Checking API" : apiStatus === "connected" ? "API connected" : "API offline"}</span>
				</div>
			</section>

			<section className="section-block">
				<div className="section-heading">
					<div><span className="section-kicker">AVAILABLE WORKFLOWS</span><h3>Choose a workspace</h3></div>
				</div>
				<div className="quick-actions" aria-label="Available workflows">
					<button className="action-card action-primary" onClick={() => onNavigate("analyzer")}>
						<span className="action-icon"><FileSearch size={20} /></span>
						<span className="action-copy"><strong>Risk Analyzer</strong><small>Classify a clause and review its risk assessment</small></span>
						<ArrowRight className="action-arrow" size={18} />
					</button>
					<button className="action-card" onClick={() => onNavigate("chat")}>
						<span className="action-icon action-icon-teal"><FileText size={20} /></span>
						<span className="action-copy"><strong>Contract Chat</strong><small>Upload a PDF and ask questions about its terms</small></span>
						<ArrowRight className="action-arrow" size={18} />
					</button>
				</div>
			</section>
		</div>
	);
}
