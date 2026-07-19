"""LLM Configuration and Initialization"""

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from config.settings import settings


def get_llm(model: str = None, temperature: float = None):
    """Get configured LLM instance"""
    return ChatGoogleGenerativeAI(
        model=model or settings.LLM_MODEL,
        temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
        google_api_key=settings.GEMINI_API_KEY,
        max_output_tokens=settings.MAX_TOKENS
    )


def get_embeddings():
    """Get embeddings model"""
    return GoogleGenerativeAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        google_api_key=settings.GEMINI_API_KEY
    )


def get_analytical_llm():
    """LLM optimized for analytical tasks"""
    return get_llm(temperature=0.2)


def get_creative_llm():
    """LLM optimized for creative suggestions"""
    return get_llm(temperature=0.8)