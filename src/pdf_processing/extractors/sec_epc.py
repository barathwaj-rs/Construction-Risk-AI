import re

from src.pdf_processing.models import PageInfo


class SECExtractor:
    """
    Extracts the main contract body from SEC EPC contracts.
    """

    def __init__(self):

        # ----------------------------------
        # Strong indicators
        # ----------------------------------

        self.strong_patterns = [

            r"\bTERMS\s+AND\s+CONDITIONS\b",

            r"\bARTICLE\s+1\b",

            r"\bDEFINITIONS\b",

            r"\bINTERPRETATION\b",

            r"\bARTICLE\s+2\b",

        ]

        # ----------------------------------
        # Medium indicators
        # ----------------------------------

        self.medium_patterns = [

            r"\bEmployer\b",

            r"\bContractor\b",

            r"\bContract Price\b",

            r"\bPerformance Security\b",

            r"\bCompletion\b",

            r"\bVariation\b",

            r"\bForce Majeure\b",

            r"\bTermination\b",

            r"\bClaims\b",

            r"\bDispute\b",

        ]

        # ----------------------------------
        # Front matter
        # ----------------------------------

        self.front_patterns = [

            r"\bTABLE OF CONTENTS\b",

            r"\bCONTENTS\b",

            r"\bINDEX\b",

            r"\bCopyright\b",

            r"\bAll Rights Reserved\b",

            r"\.{5,}",

        ]

        # ----------------------------------

    def _count_matches(self, patterns, text):

        score = 0

        for pattern in patterns:

            if re.search(pattern, text, re.IGNORECASE):
                score += 1

        return score

    # ----------------------------------

    def _page_score(self, text):

        score = 0

        score += self._count_matches(
            self.strong_patterns,
            text
        ) * 12

        score += self._count_matches(
            self.medium_patterns,
            text
        ) * 3

        score -= self._count_matches(
            self.front_patterns,
            text
        ) * 15

        return score

        # ----------------------------------

    def find_start(self, pages: list[PageInfo]) -> int:
        """
        Find the first page of the SEC EPC contract body.
        """

        best_page = 1
        best_score = float("-inf")

        for page in pages:

            text = page.cleaned_text

            if not text:
                continue

            score = self._page_score(text)

            #
            # Very strong indicators
            #

            if re.search(
                r"\bTERMS\s+AND\s+CONDITIONS\b",
                text,
                re.IGNORECASE,
            ):
                score += 80

            if re.search(
                r"\bARTICLE\s+1\b",
                text,
                re.IGNORECASE,
            ):
                score += 60

            if re.search(
                r"\bDEFINITIONS\b",
                text,
                re.IGNORECASE,
            ):
                score += 40

            if re.search(
                r"\bINTERPRETATION\b",
                text,
                re.IGNORECASE,
            ):
                score += 30

            #
            # Penalize TOC pages
            #

            dotted = len(re.findall(r"\.{5,}", text))
            score -= dotted * 2

            #
            # Penalize pages that still look like
            # front matter
            #

            front_matches = len(
                re.findall(
                    r"TABLE OF CONTENTS|CONTENTS|INDEX|Copyright|All Rights Reserved",
                    text,
                    re.IGNORECASE,
                )
            )

            score -= front_matches * 8

            #
            # Keep highest-scoring page
            #

            if score > best_score:
                best_score = score
                best_page = page.page_number

        print(
            f"[SEC EPC] Body starts at page {best_page} "
            f"(score={best_score})"
        )

        return best_page

        # ----------------------------------

    def find_end(self, pages: list[PageInfo]) -> int:
        """
        Return the last page of the SEC EPC contract body.

        SEC EPC contracts generally continue until the end of
        the document, so keep all remaining pages.
        """

        return len(pages)

    # ----------------------------------

    def extract_body(self, pages: list[PageInfo]) -> list[PageInfo]:
        """
        Return only the pages belonging to the contract body.
        """

        if not pages:
            return []

        start = self.find_start(pages)
        end = self.find_end(pages)

        return pages[start - 1:end]