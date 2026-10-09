from embedder import RoBERTaEmbedder
from clause_predictor import ClauseTypePredictor

embedder = RoBERTaEmbedder()
predictor = ClauseTypePredictor()

clause = """
The contractor shall complete the work within 30 days,
failing which liquidated damages shall apply.
"""

embedding = embedder.get_embedding(clause)

prediction = predictor.predict(embedding)

print("Prediction:", prediction)