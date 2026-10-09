"""
Clause segmentation for construction contracts.

Supports:

- FIDIC
- NEC
- SEC EPC
- World Bank

Features
--------
* Automatically skips front matter if body pages are unavailable.
* Supports one-line headings:
      1.1 Definitions
* Supports multi-line headings:
      1.1
      Definitions
* Tracks clause page ranges.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Heading:

    number: str
    title: str
    level: int
    consumed: int

import re

from src.pdf_processing.models import PDFInfo
from .models import Clause, Contract, ContractMetadata


class ClauseSegmenter:

    def __init__(self):

        # Numeric clause numbers
        self.number_pattern = re.compile(
            r"^\d+(?:\.\d+)*$"
        )

        # Clause 20 Payment
        self.clause_pattern = re.compile(
            r"^Clause\s+(\d+(?:\.\d+)*)\s+(.+)$",
            re.IGNORECASE,
        )

        # Sub-Clause 14.7 Payment
        self.sub_clause_pattern = re.compile(
            r"^Sub-?Clause\s+(\d+(?:\.\d+)*)\s+(.+)$",
            re.IGNORECASE,
        )

        # Article
        self.article_pattern = re.compile(
            r"^Article\s+(\d+(?:\.\d+)*)\s+(.+)$",
            re.IGNORECASE,
        )

        # Section
        self.section_pattern = re.compile(
            r"^Section\s+([A-ZIVXLC0-9]+)\s+(.+)$",
            re.IGNORECASE,
        )

        # Appendix
        self.appendix_pattern = re.compile(
            r"^Appendix\s+([A-Z0-9]+)\s+(.+)$",
            re.IGNORECASE,
        )

        # Annex
        self.annex_pattern = re.compile(
            r"^Annex\s+([A-Z0-9]+)\s+(.+)$",
            re.IGNORECASE,
        )

    # ============================================================
    # PUBLIC
    # ============================================================

    def segment(self, pdf_info: PDFInfo) -> Contract:

        metadata = ContractMetadata(
            contract_name=pdf_info.file_name,
            total_pages=pdf_info.total_pages,
        )

        pages = self._select_body_pages(pdf_info)

        clauses = []

        current_number = None
        current_title = None
        current_content = []

        start_page = None
        end_page = None

        for page in pages:

            lines = [
                l.strip()
                for l in page.cleaned_text.splitlines()
                if l.strip()
            ]

            i = 0

            while i < len(lines):

                heading = self._extract_heading(lines, i)

                if heading is not None:

                    #
                    # Ignore numbering deeper than 2.
                    # Examples:
                    # 1.1.1
                    # 1.1.3.2
                    #

                    if heading.level > 2:

                        if current_number is not None:
                            current_content.append(lines[i])

                        i += 1
                        continue

                    number = heading.number
                    title = heading.title
                    consumed = heading.consumed

                    if current_number is not None:

                        clauses.append(
                            self._create_clause(
                                current_number,
                                current_title,
                                current_content,
                                start_page,
                                end_page,
                                pdf_info.contract_type,
                            )
                        )

                    current_number = number
                    current_title = title

                    current_content = []

                    start_page = page.page_number
                    end_page = page.page_number

                    i += consumed
                    continue

                if current_number is not None:

                    current_content.append(lines[i])
                    end_page = page.page_number

                i += 1

        if current_number is not None:

            clauses.append(
                self._create_clause(
                    current_number,
                    current_title,
                    current_content,
                    start_page,
                    end_page,
                    pdf_info.contract_type,
                )
            )

        return Contract(
            metadata=metadata,
            clauses=clauses,
        )

        # ============================================================
    # BODY PAGE SELECTION
    # ============================================================

    def _select_body_pages(self, pdf_info: PDFInfo):
        """
        Returns only the contract body pages.

        Priority:
        1. body_start_page/body_end_page (if available)
        2. Automatically detect body start.
        """

        if (
            pdf_info.body_start_page > 0
            and pdf_info.body_end_page >= pdf_info.body_start_page
        ):
            return [
                p
                for p in pdf_info.pages
                if pdf_info.body_start_page
                <= p.page_number
                <= pdf_info.body_end_page
            ]

        start = self._find_body_start(pdf_info)
        start = self._find_body_start(pdf_info)
        print("Detected body starts at page:", start)
        return [
            p
            for p in pdf_info.pages
            if p.page_number >= start
        ]

    def _find_body_start(self, pdf_info: PDFInfo):
        """
        Detect the first page containing the real contract body.

        Skip:
            - Contents
            - Index
            - Alphabetical definition lists
            - Flowcharts
            - Errata
        """

        for page in pdf_info.pages:

            text = page.cleaned_text.lower()

            #
            # Skip front matter
            #

            skip_words = (
                "contents",
                "index of sub-clauses",
                "definitions listed alphabetically",
                "errata",
            )

            if any(word in text for word in skip_words):
                continue

            #
            # We expect BOTH:
            #
            # 1. General Provisions
            # 2. Actual legal wording
            #

            if (
                "general provisions" in text
                and (
                    "the following words and expressions" in text
                    or "in the conditions of contract" in text
                )
            ):
                return page.page_number

        #
        # Fallback
        #

        return 1

    # ============================================================
    # HEADING EXTRACTION
    # ============================================================

    def _extract_heading(self, lines, index) -> Optional[Heading]:

        line = lines[index].strip()

        #
        # Clause xx
        #

        for pattern in (
            self.clause_pattern,
            self.sub_clause_pattern,
            self.article_pattern,
            self.section_pattern,
            self.appendix_pattern,
            self.annex_pattern,
        ):

            m = pattern.match(line)

            if m:

                return Heading(
                    number=m.group(1),
                    title=m.group(2).strip(),
                    level=1,
                    consumed=1,
                )

        #
        # One-line numeric heading
        #

        m = re.match(
            r"^(\d+(?:\.\d+)*)\s+(.+)$",
            line,
        )

        if m:

            number = m.group(1)
            title = m.group(2).strip()

            if not self._looks_like_title(title):
                return None

            return Heading(
                number=number,
                title=title,
                level=len(number.split(".")),
                consumed=1,
            )

        #
        # Multi-line numeric heading
        #

        if self.number_pattern.fullmatch(line):

            if index + 1 >= len(lines):
                return None

            title = lines[index + 1].strip()

            if not self._looks_like_title(title):
                return None

            return Heading(
                number=line,
                title=title,
                level=len(line.split(".")),
                consumed=2,
            )

        return None

    # ============================================================
    # TITLE VALIDATION
    # ============================================================

    def _looks_like_title(self, text):

        if len(text) < 3:
            return False

        text = text.strip()

        #
        # Reject page numbers
        #

        if text.isdigit():
            return False

        #
        # Reject obvious tables
        #

        if text.startswith("<"):
            return False

        if text.startswith(">"):
            return False

        if "........" in text:
            return False

        #
        # Reject dates
        #

        if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{2,4}", text):
            return False

        #
        # Reject mostly numeric text
        #

        letters = sum(c.isalpha() for c in text)

        if letters < 2:
            return False

        #
        # Extremely long lines are usually paragraph text
        #

        if len(text) > 120:
            return False


        #
        # Reject titles that are too short
        #

        words = text.split()

        if len(words) == 1 and len(words[0]) <= 2:
            return False

        #
        # Reject symbols and timeline entries
        #

        bad_tokens = {
            "&",
            "<",
            ">",
            "▲",
            "▼",
            "►",
            "◄",
        }

        if any(token in text for token in bad_tokens):
            return False

        #
        # Reject all-uppercase abbreviations
        #

        if text.isupper() and len(text.split()) == 1:
            return False

        return True

        # ============================================================
    # CLAUSE CREATION
    # ============================================================

    def _create_clause(
        self,
        clause_number: str,
        title: str,
        content: list[str],
        start_page: int,
        end_page: int,
        contract_type,
    ) -> Clause:
        """
        Build a Clause object.
        """

        # Remove duplicate title if it appears as first content line
        if content:
            first = content[0].strip().lower()
            if first == title.strip().lower():
                content = content[1:]

        # Remove empty lines
        cleaned_content = []
        previous_blank = False

        for line in content:

            line = line.strip()

            if not line:

                if not previous_blank:
                    cleaned_content.append("")
                    previous_blank = True

                continue

            previous_blank = False
            cleaned_content.append(line)

        prefix = "CONTRACT"

        if contract_type:
            prefix = str(contract_type).split(".")[-1]

        return Clause(
            clause_uid=f"{prefix}_{clause_number}",
            clause_number=clause_number,
            title=title.strip(),
            content="\n".join(cleaned_content).strip(),
            start_page=start_page,
            end_page=end_page,
        )