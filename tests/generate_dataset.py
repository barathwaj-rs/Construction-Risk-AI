import sys
import csv
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.pdf_processing.models import PDFInfo, PageInfo
from src.clause_processing.segmenter import ClauseSegmenter


# ---------------------------------------------------------------------
# Build PDFInfo from cleaned text
# ---------------------------------------------------------------------
def build_pdf_info(txt_file: Path) -> PDFInfo:

    text = txt_file.read_text(
        encoding="utf-8",
        errors="ignore"
    )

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

            page_number = (
                line.replace("=", "")
                .replace("PAGE", "")
                .strip()
            )

            current_page = int(page_number)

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
        file_name=txt_file.stem,
        total_pages=len(pages),
        pages=pages,
    )


# ---------------------------------------------------------------------
# Export one contract
# ---------------------------------------------------------------------
def export_contract_csv(contract, contract_name, output_path):

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        output_path,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "contract_name",
            "clause_uid",
            "clause_number",
            "title",
            "content",
            "start_page",
            "end_page",
        ])

        for clause in contract.clauses:

            writer.writerow([
                contract_name,
                clause.clause_uid,
                clause.clause_number,
                clause.title,
                clause.content.replace("\n", " "),
                clause.start_page,
                clause.end_page,
            ])


# ---------------------------------------------------------------------
# Append to master dataset
# ---------------------------------------------------------------------
def append_master(contract, contract_name, writer):

    for clause in contract.clauses:

        writer.writerow([
            contract_name,
            clause.clause_uid,
            clause.clause_number,
            clause.title,
            clause.content.replace("\n", " "),
            clause.start_page,
            clause.end_page,
        ])


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------
def main():

    cleaned_folder = Path("data/cleaned_text")

    csv_folder = Path("data/csv")

    dataset_folder = Path("data/dataset")

    dataset_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    master_csv = dataset_folder / "Construction_Contracts_Raw.csv"

    txt_files = sorted(cleaned_folder.glob("*.txt"))

    if not txt_files:
        print("No cleaned text files found.")
        return

    total_contracts = 0
    total_clauses = 0

    with open(
        master_csv,
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as master:

        writer = csv.writer(master)

        writer.writerow([
            "contract_name",
            "clause_uid",
            "clause_number",
            "title",
            "content",
            "start_page",
            "end_page",
        ])

        segmenter = ClauseSegmenter()

        for txt_file in txt_files:

            print("=" * 70)
            print("Processing :", txt_file.name)

            pdf_info = build_pdf_info(txt_file)

            contract = segmenter.segment(pdf_info)

            contract_name = txt_file.stem

            output_csv = csv_folder / f"{contract_name}.csv"

            export_contract_csv(
                contract,
                contract_name,
                output_csv,
            )

            append_master(
                contract,
                contract_name,
                writer,
            )

            print("Pages   :", pdf_info.total_pages)
            print("Clauses :", len(contract.clauses))
            print("Saved   :", output_csv)

            total_contracts += 1
            total_clauses += len(contract.clauses)

    print("\n")
    print("=" * 70)
    print("DATASET CREATED")
    print("=" * 70)
    print("Contracts :", total_contracts)
    print("Clauses   :", total_clauses)
    print("Dataset   :", master_csv)


if __name__ == "__main__":
    main()