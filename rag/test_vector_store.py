from uuid import uuid4

from rag.pdf_loader import PDFLoader
from rag.text_splitter import TextSplitter
from rag.vector_store import VectorStore

document_id = str(uuid4())
pages = PDFLoader.load_pages("FIDIC_Red.pdf")
chunks = TextSplitter.split_pages(pages, document_id, "FIDIC_Red.pdf")

store = VectorStore()

print("Indexed chunks:", store.add_documents(chunks, document_id))