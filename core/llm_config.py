"""LLM Configuration and Initialization"""

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from config.settings import settings


def get_llm(model: str = None, temperature: float = None):
    """Get configured LLM instance"""
    return ChatOpenAI(
        model=model or settings.LLM_MODEL,
        temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
        api_key=settings.OPENAI_API_KEY,
        max_tokens=settings.MAX_TOKENS
    )


def get_embeddings():
    """Get embeddings model"""
    return OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.OPENAI_API_KEY
    )


def get_analytical_llm():
    """LLM optimized for analytical tasks"""
    return get_llm(temperature=0.2)


def get_creative_llm():
    """LLM optimized for creative suggestions"""
    return get_llm(temperature=0.8)
