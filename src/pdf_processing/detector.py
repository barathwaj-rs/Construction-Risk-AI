import fitz
from pathlib import Path

from src.pdf_processing.models import PDFInfo, PageInfo


class PDFDetector:

    # ----------------------------
    # Configuration
    # ----------------------------

    DIGITAL_TEXT_THRESHOLD = 300

    def __init__(self):
        pass

    # ----------------------------
    # Page Classification
    # ----------------------------

    def classify_page(
        self,
        char_count: int,
        image_count: int,
    ) -> str:

        # Blank page
        if char_count == 0 and image_count == 0:
            return "Blank"

        # Fully scanned page
        if char_count == 0 and image_count > 0:
            return "Scanned"

        # Digital page
        if char_count >= self.DIGITAL_TEXT_THRESHOLD:
            return "Digital"

        # Low text page
        return "Mixed"

    # ----------------------------
    # PDF Detection
    # ----------------------------

    def detect_pdf(self, pdf_path) -> PDFInfo:

        pdf_path = Path(pdf_path)

        print("=" * 60)
        print(f"Processing : {pdf_path.name}")
        print("=" * 60)

        pdf = fitz.open(pdf_path)

        try:

            pdf_info = PDFInfo(
                file_name=pdf_path.name,
                total_pages=len(pdf),
            )

            for page_number, page in enumerate(pdf, start=1):

                text = page.get_text().strip()

                char_count = len(text)
                word_count = len(text.split())
                image_count = len(page.get_images(full=True))

                rect = page.rect

                page_width = rect.width
                page_height = rect.height
                page_area = page_width * page_height

                page_type = self.classify_page(
                    char_count,
                    image_count,
                )

                page_info = PageInfo(
                    page_number=page_number,
                    page_type=page_type,

                    char_count=char_count,
                    word_count=word_count,
                    image_count=image_count,

                    page_width=page_width,
                    page_height=page_height,
                    page_area=page_area,

                    extracted_text=text,
                )

                pdf_info.pages.append(page_info)

                print(
                    f"Page {page_number:>3} | "
                    f"{page_type:<8} | "
                    f"Chars: {char_count:>5} | "
                    f"Words: {word_count:>4} | "
                    f"Images: {image_count}"
                )

            print("\nSummary")
            print("-" * 60)

            print(f"Total Pages   : {pdf_info.total_pages}")
            print(f"Digital Pages : {pdf_info.digital_pages}")
            print(f"Scanned Pages : {pdf_info.scanned_pages}")
            print(f"Blank Pages   : {pdf_info.blank_pages}")
            print(f"Mixed Pages   : {pdf_info.mixed_pages}")
            print(f"Document Type : {pdf_info.document_type}")

            return pdf_info

        finally:
            pdf.close()