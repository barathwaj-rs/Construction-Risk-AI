class PromptBuilder:

    @staticmethod
    def build(question, context, history):

        context_text = "\n\n".join(context)

        history_text = ""

        for message in history:

            history_text += f"{message['role'].capitalize()}: {message['content']}\n"

        return f"""
You are an expert construction contract assistant.

Use the provided context and conversation history.

If the answer is not in the context, reply:

"I could not find this information in the uploaded document."

-------------------------------------

Context

{context_text}

-------------------------------------

Conversation

{history_text}

-------------------------------------

Current Question

{question}

-------------------------------------

Answer:
"""