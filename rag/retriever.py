import logging

from chromadb import PersistentClient

from rag.embedder import Embedder
from rag.errors import EmbeddingError, RetrievalError


logger = logging.getLogger(__name__)


class Retriever:

    def __init__(self, collection=None, embedder=None):
        self.client = None
        if collection is None:
            self.client = PersistentClient(path="storage/chroma_db")
            collection = self.client.get_or_create_collection(name="construction_contracts")
        self.collection = collection
        self.embedder = embedder or Embedder()

    def retrieve(self, query: str, document_id: str, top_k: int = 5) -> list[str]:
        if not document_id:
            raise ValueError("document_id is required for isolated retrieval")
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        try:
            query_embedding = self.embedder.embed_query(query)
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"document_id": document_id},
            )
            return results.get("documents", [[]])[0] or []
        except EmbeddingError:
            raise
        except Exception as exc:
            logger.exception("Document-scoped retrieval failed for document_id=%s", document_id)
            raise RetrievalError("The requested document could not be searched.") from exc