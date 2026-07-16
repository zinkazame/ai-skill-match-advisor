"""Memory management for agents"""

from langchain.memory import ConversationBufferWindowMemory
from langchain_community.vectorstores import Chroma
from core.llm_config import get_embeddings
from config.settings import settings
from typing import Dict, Any, List
import json


class AgentMemory:
    """Persistent memory for the career advisor agents"""

    def __init__(self, user_id: str):
        self.user_id = user_id
        self.conversation_memory = ConversationBufferWindowMemory(
            k=20,
            return_messages=True
        )
        self.user_profile: Dict[str, Any] = {}
        self.skill_history: List[Dict] = []
        self.job_matches: List[Dict] = []

    def update_user_profile(self, profile_data: Dict[str, Any]):
        """Update user profile with new information"""
        self.user_profile.update(profile_data)

    def add_skill_assessment(self, assessment: Dict[str, Any]):
        """Add a skill assessment to history"""
        self.skill_history.append(assessment)

    def add_job_match(self, match: Dict[str, Any]):
        """Add a job match result"""
        self.job_matches.append(match)

    def get_context(self) -> str:
        """Get relevant context for agents"""
        return json.dumps({
            "user_profile": self.user_profile,
            "recent_skills": self.skill_history[-5:] if self.skill_history else [],
            "recent_matches": self.job_matches[-5:] if self.job_matches else []
        }, indent=2)


class VectorMemory:
    """Vector-based memory for semantic search"""

    def __init__(self, collection_name: str = "career_advisor"):
        self.embeddings = get_embeddings()
        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=settings.CHROMA_PERSIST_DIR
        )

    def add_documents(self, documents: List[str], metadata: List[Dict] = None):
        """Add documents to vector store"""
        self.vectorstore.add_texts(
            texts=documents,
            metadatas=metadata
        )

    def search(self, query: str, k: int = 5) -> List[str]:
        """Search for relevant documents"""
        results = self.vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in results]
