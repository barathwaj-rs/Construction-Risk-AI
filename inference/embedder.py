from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np


class RoBERTaEmbedder:

    def __init__(self, model_name="roberta-base"):

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

        self.model = AutoModel.from_pretrained(model_name)

        self.model.to(self.device)

        self.model.eval()


    def get_embedding(self, clause):

        inputs = self.tokenizer(
            clause,
            return_tensors="pt",
            truncation=True,
            padding=True,
            max_length=512
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        with torch.no_grad():

            outputs = self.model(**inputs)

        embedding = outputs.last_hidden_state.mean(dim=1)

        return embedding.squeeze().cpu().numpy()