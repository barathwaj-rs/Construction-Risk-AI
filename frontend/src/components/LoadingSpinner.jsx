import { LoaderCircle } from "lucide-react";

export default function LoadingSpinner() {
  return (
    <div className="loading-panel" role="status" aria-live="polite">
      <LoaderCircle className="spin" size={19} />
      <div><strong>Analysis in progress</strong><span>Evaluating the clause and preparing the assessment. This may take a moment.</span></div>
    </div>
  );
}