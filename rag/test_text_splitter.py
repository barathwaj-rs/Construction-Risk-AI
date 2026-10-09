from rag.pdf_loader import PDFLoader
from rag.text_splitter import TextSplitter

text = PDFLoader.load("FIDIC_Red.pdf")

chunks = TextSplitter.split(text)

print("Total Chunks:", len(chunks))

print("\nFirst Chunk:\n")
print(chunks[0])

print("\nSecond Chunk:\n")
print(chunks[1])