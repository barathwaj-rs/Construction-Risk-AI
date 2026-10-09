from embedder import RoBERTaEmbedder
from severity_predictor import SeverityPredictor

embedder = RoBERTaEmbedder()
predictor = SeverityPredictor()

clause = """
The contractor shall complete the work within 30 days,
failing which liquidated damages shall apply.
"""

embedding = embedder.get_embedding(clause)

prediction = predictor.predict(embedding)

print("Prediction:", prediction)