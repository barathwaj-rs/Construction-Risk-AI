
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.pdf_processing.models import PDFInfo, PageInfo
from src.clause_processing.segmenter import ClauseSegmenter


def build_pdf_info(txt_file: str) -> PDFInfo:
    """
    Convert a cleaned text file into PDFInfo.
    """

    text = Path(txt_file).read_text(encoding="utf-8")

    pages = []

    current_page = 1
    current_text = []

    for line in text.splitlines():

        if line.startswith("========== PAGE"):

            if current_text:
                pages.append(
                    PageInfo(
                        page_number=current_page,
                        page_type="Digital",
                        extracted_text="",
                        cleaned_text="\n".join(current_text),
                    )
                )

            current_text = []

            page_no = (
                line.replace("=", "")
                .replace("PAGE", "")
                .strip()
            )

            current_page = int(page_no)

        else:
            current_text.append(line)

    if current_text:
        pages.append(
            PageInfo(
                page_number=current_page,
                page_type="Digital",
                extracted_text="",
                cleaned_text="\n".join(current_text),
            )
        )

    return PDFInfo(
        file_name=Path(txt_file).stem,
        total_pages=len(pages),
        pages=pages,
    )


def main():

    pdf_info = build_pdf_info(
        "data/cleaned_text/FIDIC_Red.txt"
    )

    print(f"Body Start Page : {pdf_info.body_start_page}")
    print(f"Body End Page   : {pdf_info.body_end_page}")

    # ---------------------------------------------------------
    # DEBUG: Show pages 10-12
    # ---------------------------------------------------------

    print("\n" + "=" * 80)
    print("DEBUG: PAGES 10-12")
    print("=" * 80)

    for page in pdf_info.pages:

        if page.page_number in (13, 14, 15, 16, 17, 18):

            print("\n" + "=" * 80)
            print(f"PAGE {page.page_number}")
            print("=" * 80)

            print(page.cleaned_text[:5000])
            print()

    # ---------------------------------------------------------

    segmenter = ClauseSegmenter()

    contract = segmenter.segment(pdf_info)

    print("=" * 70)
    print("SEGMENTATION RESULT")
    print("=" * 70)

    print(f"Total Pages   : {pdf_info.total_pages}")
    print(f"Total Clauses : {len(contract.clauses)}")

    print()

    for clause in contract.clauses[:10]:

        print("-" * 70)
        print(f"UID        : {clause.clause_uid}")
        print(f"Number     : {clause.clause_number}")
        print(f"Title      : {clause.title}")
        print(f"Pages      : {clause.start_page} -> {clause.end_page}")
        print()

        print(clause.content[:250])
        print()


if __name__ == "__main__":
    main()