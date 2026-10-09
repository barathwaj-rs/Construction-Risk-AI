import importlib
import io
import os
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import chromadb
import fitz
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from rag.chatbot import RAGChatbot
from rag.errors import (
    EmbeddingError,
    EncryptedPDFError,
    InvalidPDFError,
    NoExtractableTextError,
    OCREngineUnavailableError,
    OCRProcessingError,
    OCRTimeoutError,
    VectorStoreError,
)
from rag.ingestion import index_pdf
from rag.pdf_loader import PDFLoader
from rag.retriever import Retriever
from rag.text_splitter import TextSplitter
from rag.vector_store import VectorStore


class FakeEmbedder:
    def __init__(self, fail_on=None):
        self.fail_on = fail_on

    def embed_documents(self, texts):
        if self.fail_on and any(self.fail_on in text for text in texts):
            raise EmbeddingError("mock embedding failure")
        return [self._vector(text) for text in texts]

    def embed_query(self, text):
        return self._vector(text)

    @staticmethod
    def _vector(text):
        value = text.lower()
        if "payment" in value:
            return [1.0, 0.0, 0.0]
        if "delay" in value:
            return [0.0, 1.0, 0.0]
        return [0.0, 0.0, 1.0]


class RecordingStore:
    def __init__(self, returned_count=None):
        self.chunks = []
        self.returned_count = returned_count

    def add_documents(self, chunks, document_id):
        self.chunks = chunks
        return len(chunks) if self.returned_count is None else self.returned_count


class PDFIngestionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

    def create_image_bytes(self, text):
        image = Image.new("RGB", (1200, 240), "white")
        font_path = Path("C:/Windows/Fonts/Arial.ttf")
        font = ImageFont.truetype(str(font_path), 38) if font_path.exists() else ImageFont.load_default()
        ImageDraw.Draw(image).text((35, 65), text, fill="black", font=font)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        image.close()
        return buffer.getvalue()

    def create_pdf(self, filename, page_definitions):
        path = Path(self.temp_dir.name) / filename
        document = fitz.open()
        for native_text, image_text in page_definitions:
            page = document.new_page(width=612, height=792)
            if native_text:
                page.insert_text((45, 60), native_text)
            if image_text:
                page.insert_image(
                    fitz.Rect(35, 100, 577, 260),
                    stream=self.create_image_bytes(image_text),
                )
        document.save(path)
        document.close()
        return path

    def test_text_pdf_skips_ocr_and_returns_page_stats(self):
        path = self.create_pdf("native.pdf", [("The contractor shall submit a detailed weekly report for the project period.", "")])

        with patch.dict(os.environ, {"OCR_PAGE_TIMEOUT_SECONDS": "invalid", "OCR_DOCUMENT_TIMEOUT_SECONDS": "0"}), patch(
            "rag.pdf_loader.PDFLoader._configure_tesseract"
        ) as configure, patch("rag.pdf_loader.PDFLoader._ocr_page") as ocr:
            result = PDFLoader.load_with_stats(str(path))

        configure.assert_not_called()
        ocr.assert_not_called()
        self.assertEqual(result.total_pages, 1)
        self.assertEqual(result.pages_text_extracted, 1)
        self.assertEqual(result.pages_ocr_processed, 0)

    def test_invalid_ocr_timeout_configuration_fails_only_when_ocr_is_needed(self):
        path = self.create_pdf("scan-timeout.pdf", [("", "IMAGE PAGE")])
        with patch.dict(os.environ, {"OCR_PAGE_TIMEOUT_SECONDS": "invalid"}):
            with self.assertRaisesRegex(OCRProcessingError, "must be numeric"):
                PDFLoader.load_with_stats(str(path))

    def test_scanned_page_uses_ocr_and_preserves_chunk_metadata(self):
        path = self.create_pdf("scanned.pdf", [("", "PAYMENT CERTIFICATE DUE WITHIN TWENTY EIGHT DAYS")])

        with patch("rag.pdf_loader.PDFLoader._configure_tesseract"), patch(
            "rag.pdf_loader.PDFLoader._ocr_page",
            return_value="PAYMENT CERTIFICATE DUE WITHIN TWENTY EIGHT DAYS",
        ) as ocr:
            result = PDFLoader.load_with_stats(str(path))

        ocr.assert_called_once()
        self.assertEqual(result.pages_text_extracted, 0)
        self.assertEqual(result.pages_ocr_processed, 1)
        chunks = TextSplitter.split_pages(result.pages, "scanned-id", "scanned.pdf")
        self.assertEqual(chunks[0]["metadata"]["document_id"], "scanned-id")
        self.assertEqual(chunks[0]["metadata"]["filename"], "scanned.pdf")
        self.assertEqual(chunks[0]["metadata"]["page_number"], 1)
        self.assertEqual(chunks[0]["metadata"]["extraction_method"], "ocr")

    def test_mixed_pdf_ocr_only_processes_sparse_image_page(self):
        path = self.create_pdf(
            "mixed.pdf",
            [
                ("The contractor shall submit a monthly progress report to the engineer.", ""),
                ("", "PAYMENT TERMS DUE WITHIN TWENTY EIGHT DAYS"),
            ],
        )

        with patch("rag.pdf_loader.PDFLoader._configure_tesseract"), patch(
            "rag.pdf_loader.PDFLoader._ocr_page", return_value="PAYMENT TERMS DUE WITHIN TWENTY EIGHT DAYS"
        ) as ocr:
            result = PDFLoader.load_with_stats(str(path))

        self.assertEqual(ocr.call_count, 1)
        self.assertEqual(result.total_pages, 2)
        self.assertEqual(result.pages_text_extracted, 1)
        self.assertEqual(result.pages_ocr_processed, 1)
        self.assertIn("PAYMENT TERMS", result.pages[1]["text"])
        chunks = TextSplitter.split_pages(result.pages, "mixed-id", "mixed.pdf")
        self.assertEqual({chunk["metadata"]["page_number"] for chunk in chunks}, {1, 2})
        self.assertEqual(chunks[1]["metadata"]["extraction_method"], "ocr")

    def test_sparse_native_text_is_combined_with_ocr_text(self):
        path = self.create_pdf("sparse.pdf", [("Footer text", "PAYMENT INVOICE DUE IN THIRTY DAYS")])

        with patch("rag.pdf_loader.PDFLoader._configure_tesseract"), patch(
            "rag.pdf_loader.PDFLoader._ocr_page", return_value="PAYMENT INVOICE DUE IN THIRTY DAYS"
        ):
            result = PDFLoader.load_with_stats(str(path))

        self.assertIn("Footer text", result.pages[0]["text"])
        self.assertIn("PAYMENT INVOICE", result.pages[0]["text"])
        self.assertEqual(result.pages[0]["extraction_method"], "text+ocr")

    def test_empty_pdf_has_no_usable_text_error(self):
        path = self.create_pdf("empty.pdf", [("", "")])

        with self.assertRaises(NoExtractableTextError):
            PDFLoader.load_with_stats(str(path))

    def test_ocr_setup_processing_and_timeout_failures_are_propagated(self):
        path = self.create_pdf("ocr-error.pdf", [("", "SCANNED TEXT PAGE")])

        with patch("rag.pdf_loader.PDFLoader._configure_tesseract", side_effect=OCREngineUnavailableError("missing")):
            with self.assertRaises(OCREngineUnavailableError):
                PDFLoader.load_with_stats(str(path))

        with patch("rag.pdf_loader.PDFLoader._configure_tesseract"), patch(
            "rag.pdf_loader.PDFLoader._ocr_page", side_effect=OCRProcessingError("ocr failed")
        ):
            with self.assertRaises(OCRProcessingError):
                PDFLoader.load_with_stats(str(path))

        with patch("rag.pdf_loader.PDFLoader._configure_tesseract"), patch(
            "rag.pdf_loader.PDFLoader._ocr_page", side_effect=OCRTimeoutError("timed out")
        ):
            with self.assertRaisesRegex(OCRTimeoutError, "page 1"):
                PDFLoader.load_with_stats(str(path))

    def test_invalid_and_encrypted_pdfs_are_rejected(self):
        invalid_path = Path(self.temp_dir.name) / "corrupt.pdf"
        invalid_path.write_bytes(b"not a pdf")
        with self.assertRaises(InvalidPDFError):
            PDFLoader.load_with_stats(str(invalid_path))

        encrypted_path = Path(self.temp_dir.name) / "encrypted.pdf"
        document = fitz.open()
        document.new_page().insert_text((50, 60), "Confidential contract text")
        document.save(
            encrypted_path,
            encryption=fitz.PDF_ENCRYPT_AES_256,
            owner_pw="owner-password",
            user_pw="user-password",
        )
        document.close()
        with self.assertRaises(EncryptedPDFError):
            PDFLoader.load_with_stats(str(encrypted_path))

    def test_indexing_returns_extraction_and_verified_count_stats(self):
        path = self.create_pdf("index.pdf", [("Payment terms are defined for every monthly progress valuation.", "")])
        store = RecordingStore()

        result = index_pdf(str(path), "index.pdf", "index-id", store)

        self.assertEqual(result["total_pages"], 1)
        self.assertEqual(result["pages_text_extracted"], 1)
        self.assertEqual(result["pages_ocr_processed"], 0)
        self.assertEqual(result["chunks_indexed"], len(store.chunks))

    def test_count_mismatch_is_not_reported_as_success(self):
        path = self.create_pdf("count-mismatch.pdf", [("Payment terms are defined for the project.", "")])
        with self.assertRaises(VectorStoreError):
            index_pdf(str(path), "count-mismatch.pdf", "failed-id", RecordingStore(returned_count=0))


class ChromaIsolationTests(unittest.TestCase):
    def setUp(self):
        self.client = chromadb.EphemeralClient()
        self.collection = self.client.create_collection(name=f"test-{uuid4().hex}")

    def make_chunks(self, document_id, filename, text):
        return TextSplitter.split_pages(
            [{"page_number": 1, "text": text}],
            document_id=document_id,
            filename=filename,
        )

    def test_batched_storage_and_retrieval_are_document_scoped(self):
        store = VectorStore(collection=self.collection, embedder=FakeEmbedder(), batch_size=8)
        first_chunks = [
            {
                "text": f"Payment clause number {index} assigns terms to the contractor.",
                "metadata": {"document_id": "doc-a", "filename": "a.pdf", "page_number": 1},
            }
            for index in range(37)
        ]
        second_chunks = self.make_chunks("doc-b", "b.pdf", "Payment is withheld until a separate completion milestone.")
        self.assertEqual(store.add_documents(first_chunks, "doc-a"), 37)
        self.assertEqual(store.add_documents(second_chunks, "doc-b"), len(second_chunks))
        self.collection.add(
            ids=["legacy-without-document-id"],
            documents=["Legacy payment terms without document metadata."],
            embeddings=[FakeEmbedder._vector("payment")],
        )

        results = Retriever(collection=self.collection, embedder=FakeEmbedder()).retrieve("payment terms", "doc-a", top_k=50)
        self.assertEqual(len(results), 37)
        self.assertTrue(all("contractor" in result for result in results))
        self.assertTrue(all("separate completion milestone" not in result for result in results))
        self.assertTrue(all("Legacy" not in result for result in results))

    def test_embedding_failure_removes_only_partial_document_chunks(self):
        store = VectorStore(collection=self.collection, embedder=FakeEmbedder(fail_on="trigger failure"), batch_size=1)
        store.add_documents(self.make_chunks("existing", "existing.pdf", "Payment belongs to the existing contract."), "existing")
        partial_chunks = [
            {"text": "Payment chunk indexed before failure.", "metadata": {"document_id": "failed", "filename": "failed.pdf", "page_number": 1}},
            {"text": "This chunk will trigger failure.", "metadata": {"document_id": "failed", "filename": "failed.pdf", "page_number": 1}},
        ]

        with self.assertRaises(EmbeddingError):
            store.add_documents(partial_chunks, "failed")

        self.assertEqual(self.collection.get(where={"document_id": "failed"}, include=[])["ids"], [])
        self.assertEqual(len(self.collection.get(where={"document_id": "existing"}, include=[])["ids"]), 1)


class ChatDocumentHistoryTests(unittest.TestCase):
    def test_switching_document_resets_conversation_history(self):
        class TestRetriever:
            def retrieve(self, question, document_id):
                return [f"Context for {document_id}"]

        class TestLLM:
            def __init__(self):
                self.prompts = []

            def generate(self, prompt):
                self.prompts.append(prompt)
                return "Answer"

        chatbot = RAGChatbot.__new__(RAGChatbot)
        chatbot.retriever = TestRetriever()
        chatbot.llm = TestLLM()
        chatbot.history = []
        chatbot.active_document_id = None
        chatbot.ask("Question from first contract", "doc-a")
        chatbot.ask("Question from second contract", "doc-b")

        self.assertNotIn("Question from first contract", chatbot.llm.prompts[1])
        self.assertIn("Context for doc-b", chatbot.llm.prompts[1])


class UploadAPITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class TestPipeline:
            pass

        class TestVectorStore:
            def add_documents(self, chunks, document_id):
                return len(chunks)

        class TestChatbot:
            def __init__(self):
                self.calls = []

            def ask(self, question, document_id):
                self.calls.append((question, document_id))
                return "Scoped answer"

            def clear_history(self):
                self.calls.clear()

        cls.patch_stack = ExitStack()
        cls.patch_stack.enter_context(patch("inference.pipeline.ContractRiskPipeline", TestPipeline))
        cls.patch_stack.enter_context(patch("rag.vector_store.VectorStore", TestVectorStore))
        cls.patch_stack.enter_context(patch("rag.chatbot.RAGChatbot", TestChatbot))
        cls.app_module = importlib.import_module("main")
        cls.client = TestClient(cls.app_module.app)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.patch_stack.close()

    @staticmethod
    def pdf_bytes(text="Payment is due within thirty days."):
        document = fitz.open()
        page = document.new_page()
        if text:
            page.insert_text((50, 60), text)
        content = document.tobytes()
        document.close()
        return content

    @staticmethod
    def scanned_pdf_bytes():
        image = Image.new("RGB", (1200, 240), "white")
        font_path = Path("C:/Windows/Fonts/Arial.ttf")
        font = ImageFont.truetype(str(font_path), 38) if font_path.exists() else ImageFont.load_default()
        ImageDraw.Draw(image).text((35, 65), "PAYMENT IS DUE WITHIN THIRTY DAYS", fill="black", font=font)
        image_buffer = io.BytesIO()
        image.save(image_buffer, format="PNG")
        image.close()
        document = fitz.open()
        document.new_page().insert_image(fitz.Rect(35, 100, 560, 260), stream=image_buffer.getvalue())
        content = document.tobytes()
        document.close()
        return content

    def test_upload_returns_extraction_statistics_and_verified_count(self):
        response = self.client.post(
            "/upload_pdf",
            files={"file": ("contract.pdf", self.pdf_bytes(), "application/pdf")},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["filename"], "contract.pdf")
        self.assertTrue(payload["document_id"])
        self.assertEqual(payload["total_pages"], 1)
        self.assertEqual(payload["pages_text_extracted"], 1)
        self.assertEqual(payload["pages_ocr_processed"], 0)
        self.assertGreater(payload["chunks_indexed"], 0)
        self.assertEqual(payload["chunks_extracted"], payload["chunks_indexed"])

    def test_scanned_upload_returns_ocr_page_statistics(self):
        with patch("rag.pdf_loader.PDFLoader._configure_tesseract"), patch(
            "rag.pdf_loader.PDFLoader._ocr_page", return_value="PAYMENT IS DUE WITHIN THIRTY DAYS"
        ):
            response = self.client.post(
                "/upload_pdf",
                files={"file": ("scanned-contract.pdf", self.scanned_pdf_bytes(), "application/pdf")},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["pages_ocr_processed"], 1)
        self.assertEqual(response.json()["pages_text_extracted"], 0)
        self.assertGreater(response.json()["chunks_indexed"], 0)

    def test_missing_tesseract_returns_service_unavailable(self):
        with patch(
            "rag.pdf_loader.PDFLoader._configure_tesseract",
            side_effect=OCREngineUnavailableError("Tesseract is missing"),
        ):
            response = self.client.post(
                "/upload_pdf",
                files={"file": ("scanned-contract.pdf", self.scanned_pdf_bytes(), "application/pdf")},
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("Tesseract", response.json()["detail"])

    def test_upload_rejects_zero_text_document_and_unsupported_file(self):
        empty = self.client.post(
            "/upload_pdf",
            files={"file": ("empty.pdf", self.pdf_bytes(""), "application/pdf")},
        )
        unsupported = self.client.post(
            "/upload_pdf",
            files={"file": ("contract.txt", b"not a pdf", "text/plain")},
        )

        self.assertEqual(empty.status_code, 422)
        self.assertFalse(empty.json().get("success", False))
        self.assertEqual(unsupported.status_code, 400)

    def test_chat_requires_and_forwards_document_id(self):
        response = self.client.post("/chat", json={"question": "When is payment due?", "document_id": "doc-test"})
        missing_id = self.client.post("/chat", json={"question": "When is payment due?"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": "Scoped answer"})
        self.assertEqual(self.app_module.chatbot.calls[-1], ("When is payment due?", "doc-test"))
        self.assertEqual(missing_id.status_code, 422)


if __name__ == "__main__":
    unittest.main()