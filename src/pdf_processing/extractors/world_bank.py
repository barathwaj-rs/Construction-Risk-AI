import re

from src.pdf_processing.models import PageInfo


class WorldBankExtractor:
    """
    Extracts the contract body from World Bank bidding documents.
    """

    def __init__(self):

        # -----------------------------
        # Strong indicators
        # -----------------------------

        self.strong_patterns = [

            r"\bSection\s+VII\b.*General Conditions",
            r"\bSection\s+VIII\b.*General Conditions",
            r"\bGeneral Conditions\b",
            r"\bConditions of Contract\b",
            r"\bGeneral Conditions \(GC\)\b",
            r"\bContract Data\b",
            r"\bParticular Conditions\b",

        ]

        # -----------------------------
        # Medium indicators
        # -----------------------------

        self.medium_patterns = [

            r"\bEmployer\b",
            r"\bContractor\b",
            r"\bEngineer\b",
            r"\bCommencement Date\b",
            r"\bContract Price\b",
            r"\bPerformance Security\b",
            r"\bDefects Liability\b",
            r"\bTaking Over\b",
            r"\bVariations\b",
            r"\bClaims\b",
            r"\bDispute Board\b",

        ]

        # -----------------------------
        # Bidding sections
        # -----------------------------

        self.bidding_patterns = [

            r"\bInstructions to Bidders\b",
            r"\bBid Data Sheet\b",
            r"\bEvaluation and Qualification Criteria\b",
            r"\bBidding Forms\b",
            r"\bInvitation for Bids\b",
            r"\bEligible Countries\b",
            r"\bEmployer'?s Requirements\b",
            r"\bWorks Requirements\b",
            r"\bProcurement of Works\b",
            r"\bProcurement of Plant\b",

        ]

        # -----------------------------
        # TOC indicators
        # -----------------------------

        self.toc_patterns = [

            r"\bContents\b",
            r"\bTable of Contents\b",
            r"\.{5,}",

        ]

        # --------------------------------------------------

    def _count_matches(self, patterns, text):

        score = 0

        for pattern in patterns:

            if re.search(pattern, text, re.IGNORECASE):
                score += 1

        return score

    # --------------------------------------------------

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
            self.bidding_patterns,
            text
        ) * 10

        score -= self._count_matches(
            self.toc_patterns,
            text
        ) * 15

        return score


        # --------------------------------------------------

    def find_start(self, pages: list[PageInfo]) -> int:
        """
        Find the first page of the actual contract body.

        World Bank bidding documents contain a large amount of
        bidding information before the General Conditions of
        Contract. This method locates the beginning of the
        Conditions of Contract using weighted scoring.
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
                r"Section\s+VII.*General Conditions",
                text,
                re.IGNORECASE | re.DOTALL,
            ):
                score += 80

            if re.search(
                r"Section\s+VIII.*General Conditions",
                text,
                re.IGNORECASE | re.DOTALL,
            ):
                score += 80

            if re.search(
                r"Conditions of Contract",
                text,
                re.IGNORECASE,
            ):
                score += 50

            if re.search(
                r"General Conditions\s*\(GC\)",
                text,
                re.IGNORECASE,
            ):
                score += 40

            #
            # Penalize bidding pages
            #

            bidding_matches = len(
                re.findall(
                    r"Instructions to Bidders|Bid Data Sheet|Evaluation and Qualification Criteria|Invitation for Bids|Bidding Forms",
                    text,
                    re.IGNORECASE,
                )
            )

            score -= bidding_matches * 8

            #
            # Penalize TOC pages
            #

            dotted = len(re.findall(r"\.{5,}", text))
            score -= dotted * 2

            #
            # Keep best page
            #

            if score > best_score:
                best_score = score
                best_page = page.page_number

        print(
            f"[WORLD BANK] Body starts at page {best_page} "
            f"(score={best_score})"
        )

        return best_page

        # --------------------------------------------------

    def find_end(self, pages: list[PageInfo]) -> int:
        """
        Return the last page of the contract body.

        World Bank contract documents generally continue until
        the end of the PDF, so we keep all remaining pages.
        """

        return len(pages)

    # --------------------------------------------------

    def extract_body(self, pages: list[PageInfo]) -> list[PageInfo]:
        """
        Return only the pages belonging to the contract body.
        """

        if not pages:
            return []

        start = self.find_start(pages)
        end = self.find_end(pages)

        return pages[start - 1:end]