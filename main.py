from pathlib import Path

from src.pdf_processing.detector import PDFDetector


def main():
    print("=" * 70)
    print("Construction Risk AI - PDF Processing")
    print("=" * 70)

    detector = PDFDetector()

    # Project root/data/raw_pdfs
    pdf_folder = Path("data") / "raw_pdfs"

    print(f"\nCurrent Working Directory : {Path.cwd()}")
    print(f"PDF Folder Path          : {pdf_folder.resolve()}")
    print(f"Folder Exists            : {pdf_folder.exists()}")

    if not pdf_folder.exists():
        print("\nERROR: 'data/raw_pdfs' folder does not exist.")
        return

    print("\nFiles Found in Folder:")
    print("-" * 70)

    files = list(pdf_folder.iterdir())

    if not files:
        print("Folder is empty.")
        return

    for file in files:
        print(f"{file.name}  ({file.suffix})")

    # Detect all PDF files (case-insensitive)
    pdf_files = sorted(
        [
            file
            for file in files
            if file.is_file() and file.suffix.lower() == ".pdf"
        ]
    )

    print("\nDetected PDF Files:")
    print("-" * 70)

    if not pdf_files:
        print("No PDF files detected.")
        return

    for pdf in pdf_files:
        print(pdf.name)

    print("\nStarting Analysis...")
    print("=" * 70)

    for pdf in pdf_files:
        detector.analyze_pdf(pdf)
        print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()