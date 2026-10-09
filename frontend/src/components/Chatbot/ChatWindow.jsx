import ReactMarkdown from "react-markdown";
import { useEffect, useRef } from "react";
import { Bot, FileText } from "lucide-react";

const suggestedQuestions = [
    "Summarize the main obligations",
    "Who bears delay risk?",
    "What are the payment terms?",
    "How is a variation handled?",
];

export default function ChatWindow({ messages, onSuggestion }) {
    const bottomRef = useRef(null);

    useEffect(() => {

        bottomRef.current?.scrollIntoView({
            behavior: "smooth",
        });

    }, [messages]);

    return (

            <div className="chat-transcript" aria-label="Conversation">
                {messages.length === 0 && (
                    <div className="chat-empty-state">
                        <span className="chat-empty-icon"><Bot size={23} /></span>
                        <h2>Ask about this contract</h2>
                        <p>Explore its obligations, risk allocation, payment terms, and procedures.</p>
                        <div className="suggestion-list" aria-label="Suggested questions">
                            {suggestedQuestions.map((question) => <button key={question} onClick={() => onSuggestion?.(question)}>{question}</button>)}
                        </div>
                    </div>
                )}
                {messages.map((msg, index) => (
                    <div key={`${msg.role}-${index}`} className={`message-row ${msg.role === "user" ? "message-user" : "message-assistant"}`}>
                        {msg.role !== "user" && <span className="message-avatar"><FileText size={15} /></span>}
                        <div className="message-bubble">
                            <span className="message-role">{msg.role === "user" ? "You" : "Contract assistant"}</span>
                            <div className="markdown-content"><ReactMarkdown>{msg.content}</ReactMarkdown></div>
                        </div>
                    </div>
                ))}
                <div ref={bottomRef}></div>
            </div>
    );
}