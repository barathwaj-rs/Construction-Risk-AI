import { AlertTriangle } from "lucide-react";

export default function ConfirmDialog({ isOpen, title, description, confirmLabel, onCancel, onConfirm }) {
  if (!isOpen) return null;

  return (
    <div className="dialog-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) onCancel(); }}>
      <section className="confirm-dialog" role="alertdialog" aria-modal="true" aria-labelledby="confirm-dialog-title" aria-describedby="confirm-dialog-description" onKeyDown={(event) => { if (event.key === "Escape") onCancel(); }}>
        <span className="dialog-icon"><AlertTriangle size={19} /></span>
        <h2 id="confirm-dialog-title">{title}</h2>
        <p id="confirm-dialog-description">{description}</p>
        <div className="dialog-actions">
          <button className="button-secondary" autoFocus onClick={onCancel}>Cancel</button>
          <button className="button-danger" onClick={onConfirm}>{confirmLabel}</button>
        </div>
      </section>
    </div>
  );
}