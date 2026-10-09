import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from src.clause_processing.segmenter import ClauseSegmenter


segmenter = ClauseSegmenter()

file_path = Path("data/cleaned_text/FIDIC_Red.txt")

text = file_path.read_text(encoding="utf-8")

clauses = segmenter.segment(text)

print(f"Total Clauses Found : {len(clauses)}")

for clause in clauses[:20]:

    print("=" * 80)
    print(f"Page   : {clause.page_number}")
    print(f"Number : {clause.clause_number}")
    print(f"Title  : {clause.title}")
    print()
    print(clause.content[:250])