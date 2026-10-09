from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class PageInfo:
    page_number: int
    page_type: str

    char_count: int = 0
    word_count: int = 0
    image_count: int = 0

    page_width: float = 0.0
    page_height: float = 0.0
    page_area: float = 0.0

    # Raw text immediately after extraction/OCR
    extracted_text: str = ""

    # Text after cleaning
    cleaned_text: str = ""

    ocr_confidence: float = 0.0


@dataclass
class PDFInfo:
    file_name: str
    total_pages: int

    pages: List[PageInfo] = field(default_factory=list)

    # Filled after contract type detection
    contract_type: Optional[str] = None

    # Filled after body extraction
    body_start_page: int = 0
    body_end_page: int = 0

    @property
    def digital_pages(self) -> int:
        return sum(p.page_type == "Digital" for p in self.pages)

    @property
    def scanned_pages(self) -> int:
        return sum(p.page_type == "Scanned" for p in self.pages)

    @property
    def blank_pages(self) -> int:
        return sum(p.page_type == "Blank" for p in self.pages)

    @property
    def mixed_pages(self) -> int:
        return sum(p.page_type == "Mixed" for p in self.pages)

    @property
    def document_type(self) -> str:

        if self.total_pages == 0:
            return "Unknown"

        digital_ratio = self.digital_pages / self.total_pages
        scanned_ratio = self.scanned_pages / self.total_pages

        if digital_ratio >= 0.95:
            return "Digital"

        if scanned_ratio >= 0.95:
            return "Scanned"

        return "Mixed"