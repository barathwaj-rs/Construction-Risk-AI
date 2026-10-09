"""
FIDIC contract body extractor.
"""

from __future__ import annotations

import re


class FIDICExtractor:
    """
    Extracts the contract body from FIDIC contracts.
    """

    # --------------------------------------------------------
    # START PAGE
    # --------------------------------------------------------

    def find_start(self, pages) -> int:
        """
        Locate the first page of the actual contract body.
        """

        best_index = 0
        best_score = -999

        for index, page in enumerate(pages):

            text = page.cleaned_text

            score = 0

            # -----------------------------
            # Strong indicators
            # -----------------------------

            if re.search(
                r'1\.1\.1\.2\s+"Contract Agreement"\s+means',
                text,
                re.IGNORECASE | re.DOTALL,
            ):
                score += 10

            if re.search(
                r'1\.1\.1\.1\s+"Contract"\s+means',
                text,
                re.IGNORECASE | re.DOTALL,
            ):
                score += 10

            if re.search(
                r'1\.1\.1\s+The Contract',
                text,
                re.IGNORECASE | re.DOTALL,
            ):
                score += 8

            if re.search(
                r'In the Conditions of Contract',
                text,
                re.IGNORECASE,
            ):
                score += 8

            # -----------------------------
            # Medium indicators
            # -----------------------------

            if re.search(
                r'1\.1\s+Definitions',
                text,
                re.IGNORECASE,
            ):
                score += 3

            if re.search(
                r'General\s+Provisions',
                text,
                re.IGNORECASE,
            ):
                score += 2

            # -----------------------------
            # TOC penalty
            # -----------------------------

            toc_hits = len(
                re.findall(r"\.{3,}", text)
            )

            if toc_hits > 5:
                score -= 10

            upper = text.upper()

            if "CONTENTS" in upper:
                score -= 15

            if "TABLE OF CONTENTS" in upper:
                score -= 15

            if "INDEX OF SUB-CLAUSES" in upper:
                score -= 15

            # -----------------------------

            if score > best_score:
                best_score = score
                best_index = index

        print(f"[FIDIC] Body starts at page {pages[best_index].page_number}")

        return best_index

    # --------------------------------------------------------
    # END PAGE
    # --------------------------------------------------------

    def find_end(self, pages, start_index) -> int:
        """
        Currently assume the body continues until the final page.
        """

        return len(pages) - 1

    # --------------------------------------------------------
    # BODY EXTRACTION
    # --------------------------------------------------------

    def extract_body(self, pages):
        """
        Extract only the contract body.
        """

        if not pages:
            return []

        start = self.find_start(pages)
        end = self.find_end(pages, start)

        return pages[start:end + 1]