import logging

from chromadb import PersistentClient

from rag.embedder import Embedder
from rag.errors import EmbeddingError, VectorStoreError


logger = logging.getLogger(__name__)


class VectorStore:

    def __init__(self, collection=None, embedder=None, batch_size: int = 32):
        self.client = None
        if collection is None:
            self.client = PersistentClient(path="storage/chroma_db")
            collection = self.client.get_or_create_collection(name="construction_contracts")
        self.collection = collection
        self.embedder = embedder or Embedder()
        if batch_size <= 0:
            raise ValueError("batch_size must be greater than zero")
        self.batch_size = batch_size

    def add_documents(self, chunks: list[dict], document_id: str) -> int:
        if not document_id:
            raise ValueError("document_id is required to index a document")
        if not chunks:
            raise ValueError("At least one nonempty chunk is required")

        documents = [chunk.get("text", "") for chunk in chunks]
        metadatas = [chunk.get("metadata", {}) for chunk in chunks]
        if any(not isinstance(text, str) or not text.strip() for text in documents):
            raise ValueError("Chunks must contain nonempty text")
        if any(metadata.get("document_id") != document_id for metadata in metadatas):
            raise ValueError("Every chunk must carry the requested document_id")

        try:
            existing = self.collection.get(where={"document_id": document_id}, include=[])
        except Exception as exc:
            logger.exception("Could not inspect ChromaDB for document_id=%s", document_id)
            raise VectorStoreError("ChromaDB could not be queried before indexing.") from exc
        if existing.get("ids"):
            raise VectorStoreError("This document ID is already indexed.")

        indexed_ids = []
        try:
            for start in range(0, len(documents), self.batch_size):
                batch_documents = documents[start:start + self.batch_size]
                batch_metadata = metadatas[start:start + self.batch_size]
                embeddings = self.embedder.embed_documents(batch_documents)
                if len(embeddings) != len(batch_documents):
                    raise EmbeddingError("Embedding count did not match the document batch size.")

                batch_ids = [f"{document_id}:{index:08d}" for index in range(start, start + len(batch_documents))]
                self.collection.add(
                    ids=batch_ids,
                    documents=batch_documents,
                    embeddings=embeddings,
                    metadatas=batch_metadata,
                )
                indexed_ids.extend(batch_ids)

            stored = self.collection.get(where={"document_id": document_id}, include=[])
            indexed_count = len(stored.get("ids", []))
            if indexed_count != len(indexed_ids):
                raise VectorStoreError(
                    f"ChromaDB stored {indexed_count} chunks; expected {len(indexed_ids)}."
                )

            logger.info("Indexed document_id=%s chunks=%d", document_id, indexed_count)
            return indexed_count
        except EmbeddingError:
            self._remove_document(document_id)
            raise
        except Exception as exc:
            self._remove_document(document_id)
            logger.exception("ChromaDB indexing failed for document_id=%s", document_id)
            if isinstance(exc, VectorStoreError):
                raise
            raise VectorStoreError("Chunks could not be stored and verified in ChromaDB.") from exc

    def _remove_document(self, document_id: str) -> None:
        try:
            self.collection.delete(where={"document_id": document_id})
        except Exception:
            logger.exception("Failed to clean up partial chunks for document_id=%s", document_id)