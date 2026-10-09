from rag.chatbot import RAGChatbot

chatbot = RAGChatbot()

question = input("Question: ")
document_id = input("Document ID: ").strip()

answer = chatbot.ask(question, document_id)

print("\n")
print("=" * 80)
print("ANSWER")
print("=" * 80)
print(answer)