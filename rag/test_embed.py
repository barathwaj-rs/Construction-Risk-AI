from langchain_ollama import OllamaEmbeddings

emb = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://127.0.0.1:11434"
)

vec = emb.embed_query("Construction contract")

print("Length:", len(vec))
print(vec[:5])