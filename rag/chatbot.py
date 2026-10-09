from rag.retriever import Retriever
from rag.prompt_builder import PromptBuilder
from llm.llm_engine import LLMEngine


class RAGChatbot:

    def __init__(self):

        self.retriever = Retriever()
        self.llm = LLMEngine()

        self.history = []
        self.active_document_id = None

    def clear_history(self):

        self.history = []
        self.active_document_id = None

    def ask(self, question, document_id):
        if not document_id:
            raise ValueError("document_id is required to answer contract questions")
        if document_id != self.active_document_id:
            self.history = []
            self.active_document_id = document_id

        context = self.retriever.retrieve(question, document_id)

        prompt = PromptBuilder.build(
            question,
            context,
            self.history
        )

        answer = self.llm.generate(prompt)

        self.history.append({
            "role": "user",
            "content": question
        })

        self.history.append({
            "role": "assistant",
            "content": answer
        })

        return answer