"""
RAG Types initialization and factory
"""

from .base import BaseRAG, RAGConfig, RAGResponse
from .basic_rag import BasicRAG
from .agentic_rag import AgenticRAG
from .adaptive_rag import AdaptiveRAG
from .multiquery_rag import MultiQueryRAG
from .hierarchical_rag import HierarchicalRAG


class RAGFactory:
    """Factory for creating RAG instances"""
    
    _rag_types = {
        "basic": BasicRAG,
        "agentic": AgenticRAG,
        "adaptive": AdaptiveRAG,
        "multiquery": MultiQueryRAG,
        "hierarchical": HierarchicalRAG,
    }
    
    @classmethod
    def create(cls, rag_type: str, config: RAGConfig = None, vector_db = None, llm = None) -> BaseRAG:
        """Create RAG instance"""
        rag_class = cls._rag_types.get(rag_type.lower())
        if not rag_class:
            raise ValueError(f"Unknown RAG type: {rag_type}")
        
        return rag_class(config=config, vector_db=vector_db, llm=llm)
    
    @classmethod
    def get_available_types(cls) -> List[str]:
        """Get available RAG types"""
        return list(cls._rag_types.keys())


__all__ = [
    "BaseRAG",
    "RAGConfig",
    "RAGResponse",
    "BasicRAG",
    "AgenticRAG",
    "AdaptiveRAG",
    "MultiQueryRAG",
    "HierarchicalRAG",
    "RAGFactory",
]
