import sys
from pathlib import Path

# Add the project root to Python's module search path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.pdf_processing.detector import PDFDetector
from src.pdf_processing.extractor import PDFExtractor


RAW_PDF_DIR = Path("data/raw_pdfs")

detector = PDFDetector()
extractor = PDFExtractor()

# Get all PDF files
pdf_files = sorted(RAW_PDF_DIR.glob("*.pdf"))

if not pdf_files:
    print("No PDF files found in data/raw_pdfs")
    exit()

print(f"Found {len(pdf_files)} PDF(s)\n")

for pdf_path in pdf_files:

    print("\n" + "=" * 80)
    print(f"Processing: {pdf_path.name}")
    print("=" * 80)

    # Step 1: Detect page types
    pdf_info = detector.detect_pdf(pdf_path)

    # Step 2: Extract text
    pdf_info = extractor.extract_pdf(pdf_path, pdf_info)

    print(f"\n✓ Extraction completed for {pdf_path.name}")
    print(f"Output saved to: data/extracted_text/{pdf_path.stem}.txt")

print("\n" + "=" * 80)
print("All PDFs processed successfully!")
print("=" * 80)