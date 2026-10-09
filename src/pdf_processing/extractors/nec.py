import re

from src.pdf_processing.models import PageInfo


class NECExtractor:
    """
    Extracts the main body of an NEC4 Engineering and Construction Contract.

    Strategy
    --------
    1. Skip cover pages.
    2. Ignore table of contents.
    3. Ignore foreword/preface/acknowledgements.
    4. Detect the beginning of Core Clauses.
    5. Return the page with the highest confidence score.
    """

    def __init__(self):

        # ---------- Strong indicators ----------

        self.strong_patterns = [

            r"\bCore\s+Clauses\b",
            r"\b1\s+General\b",
            r"\b2\s+The Contractor'?s main responsibilities\b",
            r"\b3\s+Time\b",
            r"\b4\s+Quality management\b",
            r"\b5\s+Payment\b",
            r"\b6\s+Compensation events\b",
        ]

        # ---------- Medium indicators ----------

        self.medium_patterns = [

            r"\bProject Manager\b",
            r"\bContractor\b",
            r"\bCompletion\b",
            r"\bDefect\b",
            r"\bCompensation event\b",
            r"\bAccepted Programme\b",
            r"\bCompletion Date\b",
            r"\bWorks Information\b",
            r"\bScope\b",
        ]

        # ---------- TOC indicators ----------

        self.toc_patterns = [

            r"TABLE OF CONTENTS",
            r"\bCONTENTS\b",
            r"\bSchedule of Options\b",
            r"\bForeword\b",
            r"\bPreface\b",
            r"\bAcknowledgements\b",
            r"\bIndex\b",
            r"\.{5,}",
        ]

        # ---------- Front matter ----------

        self.front_matter = [

            r"\bForeword\b",
            r"\bPreface\b",
            r"\bAcknowledgements\b",
            r"\bConsultative edition\b",
            r"\bFourth edition\b",
            r"\bISBN\b",
            r"\bCopyright\b",
            r"\bBritish Library\b",
        ]

    # -------------------------------------------------------

    def _count_matches(self, patterns, text):
        """
        Count regex matches.
        """

        score = 0

        for pattern in patterns:

            if re.search(pattern, text, re.IGNORECASE):
                score += 1

        return score

    # -------------------------------------------------------

    def _page_score(self, text):
        """
        Compute confidence score.
        """

        score = 0

        score += self._count_matches(
            self.strong_patterns,
            text
        ) * 10

        score += self._count_matches(
            self.medium_patterns,
            text
        ) * 3

        score -= self._count_matches(
            self.toc_patterns,
            text
        ) * 12

        score -= self._count_matches(
            self.front_matter,
            text
        ) * 6

        return score

        # -------------------------------------------------------

    def find_start(self, pages: list[PageInfo]) -> int:
        """
        Find the first page of the NEC contract body.
        """

        best_page = 0
        best_score = float("-inf")

        for page in pages:

            text = page.cleaned_text

            if not text:
                continue

            score = self._page_score(text)

            #
            # Large bonus if this looks like the beginning
            # of Core Clause 1.
            #

            if re.search(r"\b1\s+General\b", text, re.IGNORECASE):
                score += 50

            #
            # Bonus if Core Clauses appears.
            #

            if re.search(r"\bCore\s+Clauses\b", text, re.IGNORECASE):
                score += 40

            #
            # Strong indication that this is the actual
            # contract and not contents.
            #

            if re.search(
                r"\bThe Contractor'?s main responsibilities\b",
                text,
                re.IGNORECASE,
            ):
                score += 20

            #
            # Penalize pages that still look like
            # contents.
            #

            dotted_lines = len(re.findall(r"\.{5,}", text))

            score -= dotted_lines * 2

            #
            # Extra penalty for pages containing
            # many headings (typical TOC).
            #

            heading_count = len(
                re.findall(
                    r"\bOption\s+[A-Z0-9]",
                    text,
                    re.IGNORECASE,
                )
            )

            score -= heading_count

            #
            # Keep highest scoring page.
            #

            if score > best_score:
                best_score = score
                best_page = page.page_number

        print(f"[NEC] Body starts at page {best_page} (score={best_score})")

        return best_page

        # -------------------------------------------------------

    def find_end(self, pages: list[PageInfo]) -> int:
        """
        Return the last page of the contract body.

        NEC contracts normally do not contain appendices that
        should be removed, so the body extends to the end.
        """

        return len(pages)

    # -------------------------------------------------------

    def extract_body(self, pages: list[PageInfo]) -> list[PageInfo]:
        """
        Convenience method that returns only the body pages.
        """

        if not pages:
            return []

        start = self.find_start(pages)
        end = self.find_end(pages)

        return pages[start - 1:end]