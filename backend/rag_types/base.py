"""
RAG Type Implementations Base Class
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class RAGConfig:
    """Configuration for RAG"""
    top_k: int = 5
    chunk_size: int = 1000
    chunk_overlap: int = 200
    temperature: float = 0.7
    max_tokens: int = 2000
    domain: str = "general"


@dataclass
class RAGResponse:
    """RAG response structure"""
    answer: str
    sources: List[Dict[str, Any]]
    rag_type: str
    metadata: Dict[str, Any] = None


class BaseRAG(ABC):
    """Abstract base class for RAG implementations"""
    
    def __init__(self, config: RAGConfig = None):
        self.config = config or RAGConfig()
        self.rag_type = "base"
    
    @abstractmethod
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant documents"""
        pass
    
    @abstractmethod
    async def generate(self, query: str, context: str) -> str:
        """Generate answer from query and context"""
        pass
    
    @abstractmethod
    async def process(self, query: str) -> RAGResponse:
        """Process query through RAG pipeline"""
        pass
    
    async def index_documents(self, documents: List[Dict[str, Any]]):
        """Index documents for retrieval"""
        pass
