from embedder import RoBERTaEmbedder
from risk_predictor import RiskTypePredictor

embedder = RoBERTaEmbedder()
predictor = RiskTypePredictor()

clause = """
The contractor shall complete the work within 30 days,
failing which liquidated damages shall apply.
"""

embedding = embedder.get_embedding(clause)

prediction = predictor.predict(embedding)

print("Prediction:", prediction)