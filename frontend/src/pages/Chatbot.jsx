import { useState } from "react";
import { AlertCircle, FileText, RotateCcw, ShieldCheck, Upload } from "lucide-react";

import PDFUploader from "../components/Chatbot/PDFUploader";
import ChatWindow from "../components/Chatbot/ChatWindow";
import ChatInput from "../components/Chatbot/ChatInput";
import ConfirmDialog from "../components/ConfirmDialog";

import { newChat } from "../services/api";

export default function Chatbot() {
    const [messages, setMessages] = useState([]);
    const [uploaded, setUploaded] = useState(false);
    const [uploadedFile, setUploadedFile] = useState(null);
    const [uploadDetails, setUploadDetails] = useState(null);
    const [documentId, setDocumentId] = useState(null);
    const [error, setError] = useState("");
    const [question, setQuestion] = useState("");
    const [confirmation, setConfirmation] = useState(null);

    async function confirmReset() {
        try {
            await newChat();
            setMessages([]);
                setQuestion("");
            if (confirmation === "replace") {
                setUploaded(false);
                setUploadedFile(null);
                setUploadDetails(null);
                setDocumentId(null);
            }
            setError("");
        } catch (err) {
            console.error(err);
            setError(err.response?.data?.detail || "The conversation could not be reset. The current contract remains active.");
        } finally {
            setConfirmation(null);
        }
    }

    function handleUploadSuccess(file, details) {
        setUploaded(true);
        setUploadedFile(file);
        setUploadDetails(details);
        setDocumentId(details.document_id);
        setMessages([]);
        setQuestion("");
        setError("");
    }

    return (
        <div className="chat-workspace">
            {!uploaded ? <PDFUploader onUploadSuccess={handleUploadSuccess} /> : (
                <>
                    <div className="document-banner">
                        <span className="document-icon"><FileText size={19} /></span>
                        <div className="document-details"><span className="section-kicker">CURRENT UPLOAD</span><strong>{uploadDetails?.filename || uploadedFile?.name}</strong><span>{uploadDetails.chunks_indexed.toLocaleString()} chunks indexed · {uploadDetails.total_pages.toLocaleString()} pages</span><span className="document-extraction-stats">{uploadDetails.pages_text_extracted.toLocaleString()} text · {uploadDetails.pages_ocr_processed.toLocaleString()} OCR · {uploadDetails.extracted_text_length.toLocaleString()} characters</span></div>
                        <div className="document-actions">
                            <button className="button-secondary" onClick={() => setConfirmation("clear")}><RotateCcw size={15} /> Clear conversation</button>
                            <button className="button-secondary" onClick={() => setConfirmation("replace")}><Upload size={15} /> Upload another</button>
                        </div>
                    </div>
                    <div className="scope-notice is-secure"><ShieldCheck size={15} /><span>Retrieval is scoped to this contract. Existing chunks without document metadata are excluded; re-upload older contracts to index them with document isolation.</span></div>
                    <ChatWindow messages={messages} onSuggestion={setQuestion} />
                    <ChatInput setMessages={setMessages} question={question} setQuestion={setQuestion} documentId={documentId} />
                </>
            )}
            {error && <div className="alert-message" role="alert"><AlertCircle size={17} /><span>{error}</span></div>}
            <ConfirmDialog
                isOpen={Boolean(confirmation)}
                title={confirmation === "replace" ? "Upload another contract?" : "Clear this conversation?"}
                description={confirmation === "replace" ? "This clears the current conversation and returns to contract upload. The indexed document remains in the shared retrieval collection." : "This clears the visible messages and resets the assistant’s server-side conversation history."}
                confirmLabel={confirmation === "replace" ? "Continue to upload" : "Clear conversation"}
                onCancel={() => setConfirmation(null)}
                onConfirm={confirmReset}
            />
        </div>
    );
}