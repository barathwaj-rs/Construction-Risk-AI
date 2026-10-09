from rag.pdf_loader import PDFLoader

text = PDFLoader.load("FIDIC_Red.pdf")

print(text[:1000])