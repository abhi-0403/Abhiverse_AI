from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="minimax-m3:cloud"
)


def generate_response(prompt):
    """
    Streams the AI response token by token.
    """

    for chunk in llm.stream(prompt):
        yield chunk.content