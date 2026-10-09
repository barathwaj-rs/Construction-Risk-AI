import { useState } from "react";
import { LoaderCircle, Send } from "lucide-react";
import { askQuestion } from "../../services/api";

export default function ChatInput({ setMessages, question, setQuestion, documentId }) {
    const [loading, setLoading] = useState(false);

    async function sendQuestion() {
        const currentQuestion = question.trim();
        if (!currentQuestion || loading) return;

        setMessages((current) => [...current, { role: "user", content: currentQuestion }]);
        setQuestion("");
        setLoading(true);

        try {
            const response = await askQuestion(currentQuestion, documentId);
            setMessages((current) => [...current, { role: "assistant", content: response.data.answer }]);
        } catch (error) {
            console.error(error);
            setMessages((current) => [...current, { role: "assistant", content: "Unable to get a response from the server." }]);
        } finally {
            setLoading(false);
        }
    }

    function handleKeyDown(event) {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            sendQuestion();
        }
    }

    return (
        <div className="chat-composer">
            {loading && <div className="assistant-thinking" role="status"><LoaderCircle size={15} className="spin" /> Contract assistant is preparing a response…</div>}
            <div className="composer-row">
                <label className="sr-only" htmlFor="chat-question">Ask a question about the contract</label>
                <textarea
                    id="chat-question"
                    rows={2}
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask a question about the contract…"
                    disabled={loading}
                />
                <button className="send-button" type="button" onClick={sendQuestion} disabled={loading || !question.trim()} aria-label="Send question">
                    {loading ? <LoaderCircle size={17} className="spin" /> : <Send size={17} />}
                    <span>Send</span>
                </button>
            </div>
            <p className="composer-hint">Enter to send · Shift + Enter for a new line</p>
        </div>
    );
}