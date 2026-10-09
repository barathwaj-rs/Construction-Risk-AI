import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.pdf_processing.cleaner import TextCleaner

cleaner = TextCleaner()

INPUT_DIR = Path("data/extracted_text")

for file in sorted(INPUT_DIR.glob("*.txt")):
    cleaner.clean_pdf(file)

print("\nAll files cleaned successfully!")