

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from pathlib import Path

from src.pdf_processing.body_extractor import ContractBodyExtractor


def main():

    input_file = Path("data/cleaned_text/FIDIC_Yellow.txt")

    if not input_file.exists():
        print("Input file not found.")
        return

    text = input_file.read_text(
        encoding="utf-8",
        errors="ignore",
    )

    extractor = ContractBodyExtractor()

    # -------------------------------
    # Split Pages
    # -------------------------------

    pages = extractor.split_pages(text)

    print("=" * 70)
    print("PAGE INFORMATION")
    print("=" * 70)

    print(f"Total Pages : {len(pages)}")

    # -------------------------------
    # Detect Contract
    # -------------------------------

    contract_type = extractor.detect_contract_type(pages)

    print(f"Contract Type : {contract_type.value}")

    # -------------------------------
    # Find Start
    # -------------------------------

    start = extractor.find_body_start(
        pages,
        contract_type,
    )

    print(f"Body Starts At Page : {pages[start][0]}")

    # -------------------------------
    # Find End
    # -------------------------------

    end = extractor.find_body_end(
        pages,
        contract_type,
    )

    print(f"Body Ends At Page : {pages[end-1][0]}")

    print(f"Extracted Pages : {end-start}")

    # -------------------------------
    # Extract
    # -------------------------------

    body = extractor.extract(text)

    output_dir = Path("data/body_text")
    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file = output_dir / "FIDIC_Yellow_body.txt"

    output_file.write_text(
        body,
        encoding="utf-8",
    )

    print("\nExtraction Complete.")
    print(output_file)

    print("\n")
    print("=" * 70)
    print("FIRST 1000 CHARACTERS")
    print("=" * 70)

    print(body[:1000])


if __name__ == "__main__":
    main()