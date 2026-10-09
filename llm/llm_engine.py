from ollama import chat


class LLMEngine:

    def __init__(self, model="qwen3:8b"):

        self.model = model

    def generate(self, prompt):

        response = chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]