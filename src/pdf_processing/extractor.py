from pathlib import Path
import io

import cv2
import fitz
import numpy as np
import pytesseract
from PIL import Image

from .models import PDFInfo, PageInfo


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

class PDFExtractor:
    """
    Extract text from Digital, Scanned and Mixed PDF documents.
    """

    # ==========================================================
    # OCR Configuration
    # ==========================================================

    OCR_DPI = 300
    OCR_LANGUAGE = "eng"
    OCR_PSM = 6

    GAUSSIAN_KERNEL = (5, 5)
    THRESHOLD_BLOCK_SIZE = 31
    THRESHOLD_C = 15

    # ==========================================================
    # Constructor
    # ==========================================================

    def __init__(self, output_dir="data/extracted_text"):
        """
        Initialize PDF extractor.

        Parameters
        ----------
        output_dir : str | Path
            Directory where extracted text files are stored.
        """

        self.output_dir = Path(output_dir)

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ==========================================================
    # Page Rendering
    # ==========================================================

    def render_page(self, page: fitz.Page) -> np.ndarray:
        """
        Render a PDF page as a high-resolution RGB image.

        Parameters
        ----------
        page : fitz.Page

        Returns
        -------
        numpy.ndarray
            RGB page image.
        """

        matrix = fitz.Matrix(
            self.OCR_DPI / 72,
            self.OCR_DPI / 72,
        )

        pix = page.get_pixmap(matrix=matrix)

        img_bytes = pix.tobytes("png")

        img_stream = io.BytesIO(img_bytes)

        pil_image = Image.open(img_stream)

        pil_image = pil_image.convert("RGB")

        return np.array(pil_image)

    # ==========================================================
    # Image Preprocessing
    # ==========================================================

    def preprocess_image(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Preprocess image for OCR.

        Parameters
        ----------
        image : numpy.ndarray
            RGB image.

        Returns
        -------
        numpy.ndarray
            Binary image.
        """

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_RGB2GRAY,
        )

        blur = cv2.GaussianBlur(
            gray,
            self.GAUSSIAN_KERNEL,
            0,
        )

        binary = cv2.adaptiveThreshold(
            blur,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            self.THRESHOLD_BLOCK_SIZE,
            self.THRESHOLD_C,
        )

        return binary

    # ==========================================================
    # Digital PDF Extraction
    # ==========================================================

    def extract_digital_text(
        self,
        page: fitz.Page,
    ) -> str:
        """
        Extract text directly from a digital PDF page.

        Parameters
        ----------
        page : fitz.Page

        Returns
        -------
        str
        """

        return page.get_text().strip()

    # ==========================================================
    # Scanned PDF Extraction
    # ==========================================================

    def extract_scanned_text(
        self,
        page: fitz.Page,
    ) -> str:
        """
        Extract text from a scanned page using OCR.

        Parameters
        ----------
        page : fitz.Page

        Returns
        -------
        str
        """

        try:

            image = self.render_page(page)

            processed = self.preprocess_image(image)

            text = pytesseract.image_to_string(
                processed,
                lang=self.OCR_LANGUAGE,
                config=f"--psm {self.OCR_PSM}",
            )

            return text.strip()

        except Exception as e:

            print(
                f"[WARNING] OCR failed on page "
                f"{page.number + 1}: {e}"
            )

            return ""

        # ==========================================================
    # Mixed PDF Extraction
    # ==========================================================

    def extract_mixed_text(
        self,
        page: fitz.Page,
    ) -> str:
        """
        Extract text from a mixed PDF page.

        A mixed page contains both:
        - Digital text
        - Embedded images containing text

        Parameters
        ----------
        page : fitz.Page

        Returns
        -------
        str
            Combined digital and OCR text.
        """

        # Extract digital text layer
        digital_text = self.extract_digital_text(page)

        # OCR entire page
        # (Future improvement: OCR only image regions.)
        ocr_text = self.extract_scanned_text(page)

        # Merge results
        if ocr_text:
            return f"{digital_text}\n\n{ocr_text}".strip()

        return digital_text

    # ==========================================================
    # Page Dispatcher
    # ==========================================================

    def extract_page(
        self,
        page: fitz.Page,
        page_info: PageInfo,
    ) -> str:
        """
        Extract text from one page according to its detected type.

        Parameters
        ----------
        page : fitz.Page

        page_info : PageInfo

        Returns
        -------
        str
        """

        page_type = page_info.page_type

        if page_type == "Digital":
            return self.extract_digital_text(page)

        elif page_type == "Scanned":
            return self.extract_scanned_text(page)

        elif page_type == "Mixed":
            return self.extract_mixed_text(page)

        elif page_type == "Blank":
            return ""

        raise ValueError(
            f"Unknown page type: {page_type}"
        )

    # ==========================================================
    # Save Output
    # ==========================================================

    def save_output(
        self,
        output_path: Path,
        text: str,
    ) -> None:
        """
        Save extracted text to a UTF-8 encoded file.

        Parameters
        ----------
        output_path : Path

        text : str
        """

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with open(
            output_path,
            "w",
            encoding="utf-8",
        ) as file:

            file.write(text)

    # ==========================================================
    # Extract Entire PDF
    # ==========================================================

    def extract_pdf(
        self,
        pdf_path: str | Path,
        pdf_info: PDFInfo,
    ) -> PDFInfo:
        """
        Extract text from every page of a PDF.

        Parameters
        ----------
        pdf_path : str | Path

        pdf_info : PDFInfo
            Metadata produced by PDFDetector.

        Returns
        -------
        PDFInfo
            Updated PDFInfo containing extracted page text.
        """

        pdf_path = Path(pdf_path)

        document_text = []

        with fitz.open(pdf_path) as pdf:

            # Ensure detector and PDF agree
            if len(pdf) != len(pdf_info.pages):

                raise ValueError(
                    "Mismatch between PDF pages and PageInfo entries."
                )

            # Process every page
            for page, page_info in zip(pdf, pdf_info.pages):

                text = self.extract_page(
                    page,
                    page_info,
                )

                # Store extracted text
                page_info.extracted_text = text

                # Skip blank pages
                if text.strip():

                    document_text.append(
                        f"========== PAGE {page_info.page_number} ==========\n{text}"
                    )

        # Combine all pages
        full_text = "\n\n".join(document_text)

        # Save output
        output_path = (
            self.output_dir /
            f"{pdf_path.stem}.txt"
        )

        self.save_output(
            output_path,
            full_text,
        )

        return pdf_info