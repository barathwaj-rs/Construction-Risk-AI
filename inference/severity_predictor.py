import pickle
from pathlib import Path

import joblib
import numpy as np


class SeverityPredictor:

    def __init__(self):

        project_root = Path(__file__).resolve().parent.parent
        models_dir = project_root / "models"

        # Load label encoders
        with open(models_dir / "label_encoders.pkl", "rb") as f:
            self.encoders = pickle.load(f)

        self.encoder = self.encoders["Severity"]

        # Load trained XGBoost model
        self.model = joblib.load(
            models_dir / "severity_xgboost.pkl"
        )

    def predict(self, embedding):

        # XGBoost expects shape (n_samples, n_features)
        embedding = np.array(embedding).reshape(1, -1)

        predicted_class = self.model.predict(embedding)[0]

        prediction = self.encoder.inverse_transform(
            [predicted_class]
        )[0]

        return prediction