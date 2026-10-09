# Construction Contract Risk Prediction System

An AI-powered Construction Contract Risk Prediction and Recommendation System that automatically analyzes construction contracts, identifies clauses, predicts contractual risks, and provides recommendations.

---

## Features

- Page-aware PDF text extraction with selective Tesseract OCR fallback for text-sparse pages containing images

- Text Cleaning

- Clause Segmentation

- Clause Classification

- Risk Prediction

- Recommendation Generation

---

## Project Pipeline

## PDF Chat Ingestion

`POST /upload_pdf` accepts a PDF as multipart form data. PyMuPDF extracts embedded page text first. Pages with fewer than 80 usable characters and image content are rendered at 200 DPI and processed with Tesseract; ordinary text pages are not OCR-processed. Native and OCR text use the same chunking, embedding, and ChromaDB indexing path. Chunks preserve `document_id`, `filename`, `page_number`, extraction method, and detected section heading. The endpoint returns verified indexing statistics:

```json
{
  "success": true,
  "filename": "contract.pdf",
  "document_id": "generated-uuid",
  "total_pages": 12,
  "pages_processed": 12,
  "pages_text_extracted": 10,
  "pages_ocr_processed": 2,
  "extracted_text_length": 48210,
  "chunks_extracted": 108,
  "chunks_indexed": 108,
  "message": "contract.pdf indexed successfully."
}
```

Invalid PDFs return HTTP 400; password-protected PDFs and documents with no usable text return HTTP 422. Missing Tesseract returns HTTP 503. Per-page OCR defaults to a 30-second timeout, and total OCR per document defaults to 300 seconds.

### Tesseract Installation

Install the Tesseract OCR application separately from the Python package. On Windows, install the UB Mannheim Tesseract build and ensure `tesseract.exe` is on `PATH`. If it is installed elsewhere, configure its full path before starting FastAPI:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Optional settings are `TESSERACT_LANG` (default `eng`), `OCR_PAGE_TIMEOUT_SECONDS` (default `30`), and `OCR_DOCUMENT_TIMEOUT_SECONDS` (default `300`). The Python dependency is included in `requirements.txt`; install it with `pip install -r requirements.txt`.

`POST /chat` requires both `question` and the `document_id` returned by `/upload_pdf`. Retrieval is filtered to that ID, and changing the active document resets chatbot conversation history. Previously indexed ChromaDB rows without a `document_id` are left untouched and excluded from scoped retrieval; re-upload legacy contracts to index them with document metadata.
