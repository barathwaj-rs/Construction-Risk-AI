from embedder import RoBERTaEmbedder
from project_predictor import ProjectDimensionPredictor

embedder = RoBERTaEmbedder()
predictor = ProjectDimensionPredictor()

clause = """
The contractor shall complete the work within 30 days,
failing which liquidated damages shall apply.
"""

embedding = embedder.get_embedding(clause)

prediction = predictor.predict(embedding)

print("Prediction:", prediction)