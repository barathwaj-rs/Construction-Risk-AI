import sys
import csv
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.pdf_processing.models import PDFInfo, PageInfo
from src.clause_processing.segmenter import ClauseSegmenter


def build_pdf_info(txt_file: str) -> PDFInfo:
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

            current_page = int(
                line.replace("=", "")
                .replace("PAGE", "")
                .strip()
            )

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


def export_contract(contract, output_file):

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8-sig") as f:

        writer = csv.writer(f)

        writer.writerow([
            "clause_uid",
            "clause_number",
            "title",
            "content",
            "start_page",
            "end_page",
        ])

        for clause in contract.clauses:

            writer.writerow([
                clause.clause_uid,
                clause.clause_number,
                clause.title,
                clause.content.replace("\n", " "),
                clause.start_page,
                clause.end_page,
            ])

    print(f"\nCSV saved to: {output_path}")


def main():
    
    print("Starting export...")
    pdf_info = build_pdf_info(
        "data/cleaned_text/FIDIC_Red.txt"
    )

    segmenter = ClauseSegmenter()

    contract = segmenter.segment(pdf_info)

    print(f"Detected {len(contract.clauses)} clauses")

    export_contract(
        contract,
        "data/csv/FIDIC_Red_Clauses.csv",
    )


if __name__ == "__main__":
    main()