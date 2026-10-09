import { useRef, useState } from "react";
import { AlertCircle, FileText, FileUp, LoaderCircle } from "lucide-react";
import { uploadPDF } from "../../services/api";

export default function PDFUploader({ onUploadSuccess }) {
    const inputRef = useRef(null);
    const [file, setFile] = useState(null);
    const [status, setStatus] = useState("");
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState("");
    const [dragging, setDragging] = useState(false);

    function selectFile(selectedFile) {
        setError("");
        setStatus("");
        if (!selectedFile) return;
        if (!selectedFile.name.toLowerCase().endsWith(".pdf") || (selectedFile.type && selectedFile.type !== "application/pdf")) {
            setFile(null);
            setError("Choose a PDF file to continue.");
            return;
        }
        if (selectedFile.size === 0) {
            setFile(null);
            setError("This file is empty. Choose a readable PDF.");
            return;
        }
        setFile(selectedFile);
    }

    async function upload() {
        if (!file || uploading) return;
        try {
            setUploading(true);
            setError("");
            setStatus("Uploading, extracting text, and indexing contract… OCR runs only on scanned or text-sparse pages.");
            const res = await uploadPDF(file);
            if (
                res.data?.success !== true ||
                !res.data.document_id ||
                !Number.isInteger(res.data.chunks_indexed) ||
                res.data.chunks_indexed < 1
            ) {
                setStatus("");
                setError("The server did not confirm any indexed chunks. The document is not available for chat.");
                return;
            }
            setStatus(res.data.message || "Contract indexed.");
            onUploadSuccess?.(file, res.data);
        } catch (err) {
            setStatus("");
            setError(err.response?.data?.detail || err.message || "Upload or indexing failed. Check the PDF and API connection, then try again.");
        } finally {
            setUploading(false);
        }
    }

    return (
        <section className="upload-workspace panel">
            <div className="panel-heading">
                <div><h3>Index a contract</h3><p>Upload a PDF to make its text available to the contract assistant.</p></div>
                <span className="upload-format"><FileText size={15} /> PDF</span>
            </div>
            <input
                ref={inputRef}
                type="file"
                accept=".pdf"
                hidden
                onChange={(event) => selectFile(event.target.files?.[0])}
            />
            <div
                className={`upload-dropzone${dragging ? " is-dragging" : ""}`}
                role="button"
                tabIndex={0}
                onClick={() => inputRef.current?.click()}
                onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); inputRef.current?.click(); } }}
                onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onDrop={(event) => { event.preventDefault(); setDragging(false); selectFile(event.dataTransfer.files?.[0]); }}
                aria-label="Choose or drop a construction contract PDF"
            >
                <span className="upload-icon"><FileUp size={22} /></span>
                <strong>Drop a contract PDF here</strong>
                <span>or <span className="upload-link">browse files</span></span>
            </div>
            {file && <div className="selected-file"><FileText size={19} /><div><strong>{file.name}</strong><span>{(file.size / 1024 / 1024).toFixed(2)} MB</span></div><button className="button-primary" onClick={upload} disabled={uploading}>{uploading ? <LoaderCircle size={16} className="spin" /> : <FileUp size={16} />}{uploading ? "Indexing" : "Upload and index"}</button></div>}
            {uploading && <div className="upload-progress" role="status"><LoaderCircle size={16} className="spin" /><span>Reading embedded text; applying OCR to scanned pages when needed; then embedding and indexing…</span></div>}
            {status && !uploading && <div className="success-message" role="status"><span className="success-dot" />{status}</div>}
            {error && <div className="alert-message" role="alert"><AlertCircle size={17} /><span>{error}</span></div>}
        </section>
    );
}