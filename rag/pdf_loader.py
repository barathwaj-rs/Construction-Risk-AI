import io
import logging
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import fitz
from PIL import Image

try:
    import pytesseract
except ImportError:
    pytesseract = None

from rag.errors import (
    EncryptedPDFError,
    InvalidPDFError,
    NoExtractableTextError,
    OCREngineUnavailableError,
    OCRProcessingError,
    OCRTimeoutError,
    PDFProcessingError,
)


logger = logging.getLogger(__name__)
MIN_USABLE_PAGE_CHARACTERS = 80
DEFAULT_OCR_PAGE_TIMEOUT_SECONDS = 30
DEFAULT_OCR_DOCUMENT_TIMEOUT_SECONDS = 300
SECTION_HEADING_PATTERN = re.compile(r"^\s*(?:(?:\d+\.)+\s*)?[A-Z][A-Z0-9 ,&()/'-]{4,100}\s*$")


@dataclass(frozen=True)
class PDFExtractionResult:
    pages: list[dict[str, str | int]]
    total_pages: int
    pages_text_extracted: int
    pages_ocr_processed: int
    extracted_text_length: int


class PDFLoader:

    @staticmethod
    def _section_heading(text: str) -> str | None:
        for line in text.splitlines():
            candidate = line.strip()
            if SECTION_HEADING_PATTERN.fullmatch(candidate):
                return candidate[:120]
        return None

    @staticmethod
    def _configure_tesseract() -> None:
        if pytesseract is None:
            raise OCREngineUnavailableError(
                "Python OCR support is missing. Install pytesseract and the Tesseract OCR application."
            )

        configured_path = os.getenv("TESSERACT_CMD")
        executable = configured_path or shutil.which("tesseract")
        if not executable or (configured_path and not Path(configured_path).is_file()):
            raise OCREngineUnavailableError(
                "Tesseract OCR was not found. Install it and set TESSERACT_CMD to the tesseract.exe path."
            )
        pytesseract.pytesseract.tesseract_cmd = executable

        try:
            subprocess.run(
                [executable, "--version"],
                check=True,
                capture_output=True,
                text=True,
                timeout=5,
            )
        except subprocess.TimeoutExpired as exc:
            logger.exception("Tesseract version probe timed out")
            raise OCREngineUnavailableError("Tesseract did not respond within five seconds.") from exc
        except Exception as exc:
            logger.exception("Tesseract executable could not be initialized")
            raise OCREngineUnavailableError(
                "Tesseract could not be started. Check TESSERACT_CMD and the installation."
            ) from exc

    @staticmethod
    def _ocr_page(page, timeout_seconds: float, language: str) -> str:
        try:
            pixmap = page.get_pixmap(dpi=200, alpha=False)
            image = Image.open(io.BytesIO(pixmap.tobytes("png"))).convert("RGB")
            try:
                return pytesseract.image_to_string(image, lang=language, timeout=timeout_seconds) or ""
            finally:
                image.close()
        except RuntimeError as exc:
            if "timeout" in str(exc).lower():
                raise OCRTimeoutError("OCR timed out while processing a PDF page.") from exc
            logger.exception("Tesseract failed to process a PDF page")
            raise OCRProcessingError("Tesseract failed while processing a PDF page.") from exc
        except (OCREngineUnavailableError, OCRTimeoutError, OCRProcessingError):
            raise
        except Exception as exc:
            logger.exception("Tesseract failed to process a PDF page")
            raise OCRProcessingError("Tesseract failed while processing a PDF page.") from exc

    @staticmethod
    def load_with_stats(pdf_path: str) -> PDFExtractionResult:
        try:
            document = fitz.open(pdf_path)
        except Exception as exc:
            logger.exception("Could not open uploaded PDF")
            raise InvalidPDFError("The uploaded file is not a readable PDF.") from exc

        try:
            if document.needs_pass:
                raise EncryptedPDFError("This PDF is password-protected and cannot be indexed without a password.")

            pages = []
            extracted_characters = 0
            page_count = document.page_count
            pages_text_extracted = 0
            pages_ocr_processed = 0
            ocr_started_at = None
            page_timeout = None
            document_timeout = None
            ocr_language = os.getenv("TESSERACT_LANG", "eng")

            for page_number, page in enumerate(document, start=1):
                try:
                    page_text = page.get_text("text") or ""
                except Exception as exc:
                    logger.exception("Text extraction failed on PDF page %d", page_number)
                    raise PDFProcessingError(f"Text extraction failed on page {page_number}.") from exc

                usable_characters = len(page_text.strip())
                try:
                    has_images = bool(page.get_images(full=True))
                except Exception:
                    logger.warning("Image inspection failed on PDF page %d; using text extraction only", page_number, exc_info=True)
                    has_images = False

                use_ocr = usable_characters < MIN_USABLE_PAGE_CHARACTERS and has_images
                extraction_method = "text"
                if usable_characters > 0:
                    pages_text_extracted += 1
                if use_ocr:
                    if page_timeout is None or document_timeout is None:
                        try:
                            page_timeout = float(os.getenv("OCR_PAGE_TIMEOUT_SECONDS", DEFAULT_OCR_PAGE_TIMEOUT_SECONDS))
                            document_timeout = float(os.getenv("OCR_DOCUMENT_TIMEOUT_SECONDS", DEFAULT_OCR_DOCUMENT_TIMEOUT_SECONDS))
                        except ValueError as exc:
                            raise OCRProcessingError("OCR timeout settings must be numeric values.") from exc
                        if page_timeout <= 0 or document_timeout <= 0:
                            raise OCRProcessingError("OCR timeout settings must be greater than zero.")
                    if ocr_started_at is None:
                        PDFLoader._configure_tesseract()
                        ocr_started_at = time.monotonic()

                    remaining = document_timeout - (time.monotonic() - ocr_started_at)
                    if remaining <= 0:
                        raise OCRTimeoutError(
                            f"OCR exceeded the {document_timeout:g}-second document processing limit."
                        )
                    try:
                        ocr_text = PDFLoader._ocr_page(page, min(page_timeout, remaining), ocr_language)
                    except OCRTimeoutError as exc:
                        raise OCRTimeoutError(f"OCR timed out on PDF page {page_number}.") from exc
                    if not ocr_text.strip() and not page_text.strip():
                        raise OCRProcessingError(f"OCR did not recognize usable text on PDF page {page_number}.")
                    if ocr_text.strip():
                        page_text = "\n".join(part for part in (page_text.strip(), ocr_text.strip()) if part)
                    extraction_method = "text+ocr" if usable_characters else "ocr"
                    pages_ocr_processed += 1

                extracted_characters += len(page_text.strip())
                page_data: dict[str, str | int] = {
                    "page_number": page_number,
                    "text": page_text,
                    "extraction_method": extraction_method,
                }
                section_heading = PDFLoader._section_heading(page_text)
                if section_heading:
                    page_data["section_heading"] = section_heading
                pages.append(page_data)

            logger.info(
                "PDF extraction completed: pages=%d native_text_pages=%d ocr_pages=%d extracted_characters=%d",
                page_count,
                pages_text_extracted,
                pages_ocr_processed,
                extracted_characters,
            )

            if extracted_characters == 0:
                raise NoExtractableTextError(
                    f"No usable text was extracted from this {page_count}-page PDF. "
                    "The document may be blank or its scanned text may be unreadable."
                )

            return PDFExtractionResult(
                pages=pages,
                total_pages=page_count,
                pages_text_extracted=pages_text_extracted,
                pages_ocr_processed=pages_ocr_processed,
                extracted_text_length=extracted_characters,
            )
        except PDFProcessingError:
            raise
        except Exception as exc:
            logger.exception("Unexpected failure while extracting PDF text")
            raise PDFProcessingError("The PDF could not be processed for text extraction.") from exc
        finally:
            document.close()

    @staticmethod
    def load_pages(pdf_path: str) -> list[dict[str, str | int]]:
        return PDFLoader.load_with_stats(pdf_path).pages

    @staticmethod
    def load(pdf_path: str) -> str:
        pages = PDFLoader.load_pages(pdf_path)
        return "\n\n".join(page["text"] for page in pages if isinstance(page["text"], str))