from embedder import RoBERTaEmbedder

embedder = RoBERTaEmbedder()

clause = """
The contractor shall complete the work within 30 days,
failing which liquidated damages shall apply.
"""

embedding = embedder.get_embedding(clause)

print(embedding.shape)

print(type(embedding))