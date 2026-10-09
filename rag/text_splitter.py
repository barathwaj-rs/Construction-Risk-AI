from langchain_text_splitters import RecursiveCharacterTextSplitter


DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 100


class TextSplitter:

    @staticmethod
    def _create_splitter(chunk_size: int = DEFAULT_CHUNK_SIZE, chunk_overlap: int = DEFAULT_CHUNK_OVERLAP):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be nonnegative and smaller than chunk_size")

        return RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            add_start_index=True,
        )

    @staticmethod
    def split(text: str, chunk_size: int = DEFAULT_CHUNK_SIZE, chunk_overlap: int = DEFAULT_CHUNK_OVERLAP) -> list[str]:
        if not text or not text.strip():
            return []
        return [chunk for chunk in TextSplitter._create_splitter(chunk_size, chunk_overlap).split_text(text) if chunk.strip()]

    @staticmethod
    def split_pages(
        pages: list[dict[str, str | int]],
        document_id: str,
        filename: str,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    ) -> list[dict[str, str | int]]:
        if not document_id or not filename:
            raise ValueError("document_id and filename are required for page-aware splitting")

        page_texts = []
        metadatas = []
        for page in pages:
            page_text = page.get("text", "")
            if not isinstance(page_text, str) or not page_text.strip():
                continue
            page_texts.append(page_text)
            metadata = {
                "document_id": document_id,
                "filename": filename,
                "page_number": int(page["page_number"]),
            }
            extraction_method = page.get("extraction_method")
            if extraction_method:
                metadata["extraction_method"] = str(extraction_method)
            section_heading = page.get("section_heading")
            if section_heading:
                metadata["section_heading"] = str(section_heading)[:120]
            metadatas.append(metadata)

        if not page_texts:
            return []

        documents = TextSplitter._create_splitter(chunk_size, chunk_overlap).create_documents(page_texts, metadatas)
        return [
            {"text": document.page_content.strip(), "metadata": document.metadata}
            for document in documents
            if document.page_content.strip()
        ]