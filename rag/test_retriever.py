from rag.retriever import Retriever

retriever = Retriever()
document_id = input("Document ID: ").strip()

results = retriever.retrieve(
    "What are the contractor's obligations regarding delays?",
    document_id,
)

print("\nRetrieved Chunks\n")

for i, chunk in enumerate(results, start=1):

    print("=" * 80)
    print(f"Chunk {i}\n")
    print(chunk)