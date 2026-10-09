import logging

from rag.pdf_loader import PDFLoader
from rag.text_splitter import TextSplitter
from rag.errors import NoExtractableTextError, VectorStoreError


logger = logging.getLogger(__name__)


def index_pdf(pdf_path: str, filename: str, document_id: str, vector_store) -> dict:
    extraction = PDFLoader.load_with_stats(pdf_path)
    chunks = TextSplitter.split_pages(extraction.pages, document_id=document_id, filename=filename)
    logger.info(
        "Prepared upload filename=%s document_id=%s pages=%d text_pages=%d ocr_pages=%d extracted_characters=%d chunks=%d",
        filename,
        document_id,
        extraction.total_pages,
        extraction.pages_text_extracted,
        extraction.pages_ocr_processed,
        extraction.extracted_text_length,
        len(chunks),
    )

    if not chunks:
        raise NoExtractableTextError(
            "No nonempty text chunks could be generated. If this PDF is scanned, OCR is required before indexing."
        )

    chunks_indexed = vector_store.add_documents(chunks, document_id=document_id)
    if chunks_indexed != len(chunks):
        raise VectorStoreError(
            f"Only {chunks_indexed} of {len(chunks)} extracted chunks were verified in ChromaDB."
        )

    logger.info(
        "Upload indexed filename=%s document_id=%s pages=%d text_pages=%d ocr_pages=%d extracted_characters=%d chunks_extracted=%d chunks_indexed=%d",
        filename,
        document_id,
        extraction.total_pages,
        extraction.pages_text_extracted,
        extraction.pages_ocr_processed,
        extraction.extracted_text_length,
        len(chunks),
        chunks_indexed,
    )
    return {
        "total_pages": extraction.total_pages,
        "pages_processed": extraction.total_pages,
        "pages_text_extracted": extraction.pages_text_extracted,
        "pages_ocr_processed": extraction.pages_ocr_processed,
        "extracted_text_length": extraction.extracted_text_length,
        "chunks_extracted": len(chunks),
        "chunks_indexed": chunks_indexed,
    }