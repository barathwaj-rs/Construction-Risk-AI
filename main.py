import logging
import os
import tempfile
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from inference.pipeline import ContractRiskPipeline

from rag.vector_store import VectorStore
from rag.chatbot import RAGChatbot
from rag.errors import EmbeddingError, PDFProcessingError, RetrievalError, VectorStoreError
from rag.ingestion import index_pdf


logger = logging.getLogger(__name__)

app = FastAPI(title="Construction Risk AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Loading pipeline...")
pipeline = ContractRiskPipeline()

print("Loading RAG...")
vector_store = VectorStore()
chatbot = RAGChatbot()

print("All services loaded.")


class ClauseRequest(BaseModel):
    clause: str


class ChatRequest(BaseModel):
    question: str
    document_id: str = Field(min_length=1)


class UploadResponse(BaseModel):
    success: bool
    filename: str
    document_id: str
    total_pages: int
    pages_processed: int
    pages_text_extracted: int
    pages_ocr_processed: int
    extracted_text_length: int
    chunks_extracted: int
    chunks_indexed: int
    message: str


@app.get("/")
def home():
    return {
        "message": "Construction Risk AI API is running."
    }


@app.post("/analyze")
def analyze(request: ClauseRequest):

    return pipeline.analyze(request.clause)


@app.post("/upload_pdf", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a file with a .pdf extension.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")

    document_id = str(uuid4())
    logger.info("Received PDF upload filename=%s bytes=%d document_id=%s", filename, len(content), document_id)
    os.makedirs("temp", exist_ok=True)
    file_path = None

    try:
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".pdf", prefix="upload-", dir="temp", delete=False) as staged_file:
            staged_file.write(content)
            file_path = staged_file.name

        diagnostics = await run_in_threadpool(index_pdf, file_path, filename, document_id, vector_store)
        return UploadResponse(
            success=True,
            filename=filename,
            document_id=document_id,
            total_pages=diagnostics["total_pages"],
            pages_processed=diagnostics["pages_processed"],
            pages_text_extracted=diagnostics["pages_text_extracted"],
            pages_ocr_processed=diagnostics["pages_ocr_processed"],
            extracted_text_length=diagnostics["extracted_text_length"],
            chunks_extracted=diagnostics["chunks_extracted"],
            chunks_indexed=diagnostics["chunks_indexed"],
            message=f"{filename} indexed successfully.",
        )
    except PDFProcessingError as exc:
        logger.warning("PDF upload rejected filename=%s document_id=%s reason=%s", filename, document_id, exc)
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except EmbeddingError as exc:
        logger.exception("Embedding failed for upload filename=%s document_id=%s", filename, document_id)
        raise HTTPException(
            status_code=503,
            detail="Embedding generation failed. Confirm Ollama is running and nomic-embed-text is available.",
        ) from exc
    except VectorStoreError as exc:
        logger.exception("Vector indexing failed for upload filename=%s document_id=%s", filename, document_id)
        raise HTTPException(status_code=500, detail="The extracted chunks could not be indexed in ChromaDB.") from exc
    except Exception as exc:
        logger.exception("Unexpected PDF ingestion failure filename=%s document_id=%s", filename, document_id)
        raise HTTPException(status_code=500, detail="PDF processing failed; the document was not reported as indexed.") from exc
    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                logger.warning("Could not remove temporary upload file for document_id=%s", document_id, exc_info=True)


@app.post("/chat")
def chat(request: ChatRequest):
    try:
        answer = chatbot.ask(request.question, request.document_id)
    except EmbeddingError as exc:
        logger.exception("Chat embedding failed for document_id=%s", request.document_id)
        raise HTTPException(status_code=503, detail="The embedding service is unavailable.") from exc
    except RetrievalError as exc:
        logger.exception("Chat retrieval failed for document_id=%s", request.document_id)
        raise HTTPException(status_code=500, detail="The requested document could not be searched.") from exc
    return {"answer": answer}


@app.post("/new_chat")
def new_chat():

    chatbot.clear_history()

    return {
        "message": "Conversation cleared."
    }