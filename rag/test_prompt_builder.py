from rag.retriever import Retriever
from rag.prompt_builder import PromptBuilder

retriever = Retriever()
document_id = input("Document ID: ").strip()

question = "What are the contractor's obligations regarding delays?"

chunks = retriever.retrieve(question, document_id)

prompt = PromptBuilder.build(
    question,
    chunks
)

print(prompt)