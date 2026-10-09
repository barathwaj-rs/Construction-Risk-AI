import axios from "axios";

const api = axios.create({
    baseURL: "http://127.0.0.1:8000",
});

export default api;

export const checkApiStatus = () => api.get("/");

// Risk Analyzer
export const analyzeClause = (clause) =>
    api.post("/analyze", { clause });

// PDF Upload
export const uploadPDF = (file) => {
    const formData = new FormData();
    formData.append("file", file);

    return api.post("/upload_pdf", formData);
};

// Chatbot
export const askQuestion = (question, documentId) =>
    api.post("/chat", { question, document_id: documentId });

export const newChat = () =>
    api.post("/new_chat");