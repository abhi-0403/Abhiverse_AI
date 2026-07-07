from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="MINIMAX_MODEL"
)


def generate_response(prompt):
    """
    Streams the AI response token by token.
    """

    for chunk in llm.stream(prompt):
        yield chunk.content