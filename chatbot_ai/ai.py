
from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="gemma3:4b",
    base_url="http://127.0.0.1:11434",
    temperature=0.7,
    keep_alive="5m",
)

def generate_response(prompt):
    """
    Streams responses from the locally running Gemma model.
    """
    for chunk in llm.stream(prompt):
        if chunk.content:
            yield chunk.content
