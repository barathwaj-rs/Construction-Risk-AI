from pathlib import Path
import re
import unicodedata

from src.pdf_processing.models import PDFInfo

class TextCleaner:
    """
    Cleans extracted text from construction contract PDFs.

    Cleaning operations:
    - Unicode normalization
    - Header/footer removal
    - Page number removal
    - Hyphenated word repair
    - Whitespace normalization
    - Duplicate line removal
    """

    OUTPUT_DIR = Path("data/cleaned_text")

    # Repeated headers/footers commonly found in contract PDFs
    HEADER_PATTERNS = [
        r"FIDIC.*",
        r"Conditions of Contract.*",
        r"General Conditions.*",
        r"Particular Conditions.*",
        r"World Bank.*",
        r"ENGINEERING AND CONSTRUCTION CONTRACT.*",
        r"www\..*",
        r"http.*",
        r"Copyright.*",
        r"All rights reserved.*",
    ]

    def __init__(self):
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------
    # Unicode Normalization
    # ---------------------------------------------------------

    def normalize_unicode(self, text: str) -> str:
        """
        Normalize unicode characters produced by OCR.
        """

        text = unicodedata.normalize("NFKC", text)

        replacements = {
            "\u2018": "'",
            "\u2019": "'",
            "\u201C": '"',
            "\u201D": '"',
            "\u2013": "-",
            "\u2014": "-",
            "\u2026": "...",
            "\ufb01": "fi",
            "\ufb02": "fl",
            "\xa0": " ",
        }

        for old, new in replacements.items():
            text = text.replace(old, new)

        return text

    # ---------------------------------------------------------
    # Remove Headers / Footers
    # ---------------------------------------------------------

    def remove_headers_footers(self, text: str) -> str:
        """
        Remove repeated document headers and footers.
        """

        lines = text.splitlines()
        cleaned = []

        for line in lines:

            line = line.strip()

            if not line:
                cleaned.append("")
                continue

            remove = False

            for pattern in self.HEADER_PATTERNS:
                if re.fullmatch(pattern, line, flags=re.IGNORECASE):
                    remove = True
                    break

            if not remove:
                cleaned.append(line)

        return "\n".join(cleaned)

    # ---------------------------------------------------------
    # Remove Page Numbers
    # ---------------------------------------------------------

    def remove_page_numbers(self, text: str) -> str:
        """
        Remove common page numbering patterns.
        """

        patterns = [
            r"^\d+$",
            r"^Page\s+\d+$",
            r"^Page\s+\d+\s+of\s+\d+$",
            r"^\d+\s+of\s+\d+$",
            r"^-+\s*\d+\s*-+$",
        ]

        lines = text.splitlines()
        cleaned = []

        for line in lines:

            line = line.strip()

            remove = False

            for pattern in patterns:
                if re.fullmatch(pattern, line, flags=re.IGNORECASE):
                    remove = True
                    break

            if not remove:
                cleaned.append(line)

        return "\n".join(cleaned)

    # ---------------------------------------------------------
    # Fix Hyphenation
    # ---------------------------------------------------------

    def fix_hyphenation(self, text: str) -> str:
        """
        Join words broken across lines.

        Example:
            construc-
            tion

        becomes

            construction
        """

        return re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)

    # ---------------------------------------------------------
    # Normalize Whitespace
    # ---------------------------------------------------------

    def normalize_whitespace(self, text: str) -> str:
        """
        Normalize spaces and blank lines.
        """

        lines = []

        for line in text.splitlines():
            line = re.sub(r"[ \t]+", " ", line)
            lines.append(line.strip())

        text = "\n".join(lines)

        # Keep at most one blank line
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    # ---------------------------------------------------------
    # Remove Duplicate Lines
    # ---------------------------------------------------------

    def remove_duplicate_lines(self, text: str) -> str:
        """
        Remove immediately repeated OCR lines.
        """

        lines = text.splitlines()

        cleaned = []

        previous = None

        for line in lines:

            if line == previous:
                continue

            cleaned.append(line)
            previous = line

        return "\n".join(cleaned)

    # ---------------------------------------------------------
    # Clean Text
    # ---------------------------------------------------------

    def clean_page(self, text: str) -> str:
        """
        Apply all cleaning operations.
        """

        text = self.normalize_unicode(text)
        text = self.fix_hyphenation(text)
        text = self.remove_headers_footers(text)
        text = self.remove_page_numbers(text)
        text = self.normalize_whitespace(text)
        text = self.remove_duplicate_lines(text)

        return text

    # ---------------------------------------------------------
    # Save Output
    # ---------------------------------------------------------

    def save_output(self, filename: str, text: str) -> Path:
        """
        Save cleaned text.
        """

        output_path = self.OUTPUT_DIR / filename

        output_path.write_text(
            text,
            encoding="utf-8",
        )

        return output_path

    # ---------------------------------------------------------
    # Statistics
    # ---------------------------------------------------------

    def get_statistics(self, original_text: str, cleaned_text: str) -> dict:
        """
        Calculate statistics before and after cleaning.
        """

        before_chars = len(original_text)
        after_chars = len(cleaned_text)

        before_lines = len(original_text.splitlines())
        after_lines = len(cleaned_text.splitlines())

        before_words = len(original_text.split())
        after_words = len(cleaned_text.split())

        return {
            "before_chars": before_chars,
            "after_chars": after_chars,
            "before_lines": before_lines,
            "after_lines": after_lines,
            "before_words": before_words,
            "after_words": after_words,
        }

    # ---------------------------------------------------------
    # Print Statistics
    # ---------------------------------------------------------

    def print_statistics(self, filename: str, stats: dict):
        """
        Print cleaning statistics.
        """

        char_reduction = (
            (stats["before_chars"] - stats["after_chars"])
            / stats["before_chars"]
        ) * 100

        line_reduction = (
            (stats["before_lines"] - stats["after_lines"])
            / stats["before_lines"]
        ) * 100

        word_reduction = (
            (stats["before_words"] - stats["after_words"])
            / stats["before_words"]
        ) * 100

        print("\n" + "-" * 50)
        print(filename)
        print("-" * 50)

        print(f"Characters Before : {stats['before_chars']:,}")
        print(f"Characters After  : {stats['after_chars']:,}")

        print()

        print(f"Lines Before      : {stats['before_lines']:,}")
        print(f"Lines After       : {stats['after_lines']:,}")

        print()

        print(f"Words Before      : {stats['before_words']:,}")
        print(f"Words After       : {stats['after_words']:,}")

        print()

        print("Reduction")
        print(f"Characters : {char_reduction:.2f}%")
        print(f"Lines      : {line_reduction:.2f}%")
        print(f"Words      : {word_reduction:.2f}%")

    # ---------------------------------------------------------
    # Clean Entire Document
    # ---------------------------------------------------------

    def clean_pdf(
    self,
    pdf_info: PDFInfo,
    ) -> PDFInfo:
        """
        Clean every page stored inside PDFInfo.
        """

        document_text = []

        for page in pdf_info.pages:

            cleaned = self.clean_page(
                page.extracted_text
            )

            page.cleaned_text = cleaned

            if cleaned.strip():

                document_text.append(
                    f"========== PAGE {page.page_number} ==========\n{cleaned}"
                )

        # Save entire cleaned document (optional)
        output_text = "\n\n".join(document_text)

        self.save_output(
            pdf_info.file_name.replace(".pdf", ".txt"),
            output_text,
        )

        return pdf_info