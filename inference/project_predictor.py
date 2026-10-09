import pickle
from pathlib import Path

import torch

from inference.model_architectures import LSTMClassifier


class ProjectDimensionPredictor:

    def __init__(self):

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        project_root = Path(__file__).resolve().parent.parent
        models_dir = project_root / "models"

        # Load label encoders
        with open(models_dir / "label_encoders.pkl", "rb") as f:
            self.encoders = pickle.load(f)

        self.encoder = self.encoders["Project Dimension"]

        # Create model
        self.model = LSTMClassifier(
            input_size=768,
            hidden_size=128,
            output_size=len(self.encoder.classes_)
        )

        # Load trained weights
        self.model.load_state_dict(
            torch.load(
                models_dir / "project_dimension_lstm.pth",
                map_location=self.device
            )
        )

        self.model.to(self.device)
        self.model.eval()

    def predict(self, embedding):

        embedding = (
            torch.tensor(embedding, dtype=torch.float32)
            .unsqueeze(0)      # Batch dimension
            .unsqueeze(1)      # Sequence length = 1
            .to(self.device)
        )

        with torch.no_grad():
            output = self.model(embedding)
            predicted_class = torch.argmax(output, dim=1).item()

        prediction = self.encoder.inverse_transform(
            [predicted_class]
        )[0]

        return prediction