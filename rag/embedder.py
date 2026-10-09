import logging
import math

from langchain_ollama import OllamaEmbeddings

from rag.errors import EmbeddingError


logger = logging.getLogger(__name__)


class Embedder:

    def __init__(self):

        self.model = OllamaEmbeddings(
            model="nomic-embed-text",
            base_url="http://127.0.0.1:11434"
        )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts or any(not text.strip() for text in texts):
            raise EmbeddingError("Embedding input must contain nonempty documents.")

        try:
            embeddings = self.model.embed_documents(texts)
        except Exception as exc:
            logger.exception("Ollama document embedding failed")
            raise EmbeddingError(
                "Ollama could not generate document embeddings. Confirm Ollama is running and nomic-embed-text is installed."
            ) from exc

        self._validate_embeddings(embeddings, len(texts))
        return embeddings

    def embed_query(self, query: str) -> list[float]:
        if not query.strip():
            raise EmbeddingError("Embedding query must not be empty.")
        try:
            embedding = self.model.embed_query(query)
        except Exception as exc:
            logger.exception("Ollama query embedding failed")
            raise EmbeddingError(
                "Ollama could not generate a query embedding. Confirm Ollama is running and nomic-embed-text is installed."
            ) from exc
        self._validate_embeddings([embedding], 1)
        return embedding

    @staticmethod
    def _validate_embeddings(embeddings, expected_count: int) -> None:
        try:
            if len(embeddings) != expected_count:
                raise EmbeddingError("Ollama returned a different number of embeddings than requested.")
            if not embeddings or not embeddings[0]:
                raise EmbeddingError("Ollama returned an empty embedding.")

            dimension = len(embeddings[0])
            for embedding in embeddings:
                if len(embedding) != dimension or any(not math.isfinite(float(value)) for value in embedding):
                    raise EmbeddingError("Ollama returned malformed or incompatible embeddings.")
        except EmbeddingError:
            raise
        except (TypeError, ValueError, OverflowError) as exc:
            raise EmbeddingError("Ollama returned malformed embeddings.") from exc