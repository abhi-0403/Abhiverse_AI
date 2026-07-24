import os
from django.conf import settings
from langchain_ollama import ChatOllama

def get_llm():
    return ChatOllama(
        model=getattr(settings, "OLLAMA_MODEL", "minimax-m3:cloud"),
        temperature=getattr(settings, "OLLAMA_TEMPERATURE", 0.2),
    )