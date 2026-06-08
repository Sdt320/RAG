"""
Base interfaces for vector databases
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class SearchResult:
    """Result from vector search"""
    id: str
    text: str
    score: float
    metadata: Dict[str, Any] = None


class BaseVectorDB(ABC):
    """Abstract base class for vector databases"""
    
    def __init__(self, api_key: Optional[str] = None, host: str = "localhost", port: int = 6333):
        self.api_key = api_key
        self.host = host
        self.port = port
        self.is_connected = False
    
    @abstractmethod
    async def connect(self):
        """Connect to vector database"""
        pass
    
    @abstractmethod
    async def disconnect(self):
        """Disconnect from vector database"""
        pass
    
    @abstractmethod
    async def index_documents(self, documents: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Index documents with embeddings"""
        pass
    
    @abstractmethod
    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[SearchResult]:
        """Search for similar documents"""
        pass
    
    @abstractmethod
    async def delete_index(self):
        """Delete entire index"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check database health"""
        pass


class MockVectorDB(BaseVectorDB):
    """Mock vector database for testing"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.documents: Dict[str, Dict] = {}
    
    async def connect(self):
        self.is_connected = True
    
    async def disconnect(self):
        self.is_connected = False
    
    async def index_documents(self, documents: List[Dict[str, Any]], embeddings: List[List[float]]):
        for doc, emb in zip(documents, embeddings):
            doc_id = doc.get("id", str(len(self.documents)))
            self.documents[doc_id] = {
                "text": doc.get("text", ""),
                "embedding": emb,
                "metadata": doc.get("metadata", {})
            }
    
    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[SearchResult]:
        # Simple cosine similarity
        import numpy as np
        
        results = []
        for doc_id, doc in self.documents.items():
            similarity = np.dot(query_embedding, doc["embedding"]) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(doc["embedding"]) + 1e-8
            )
            results.append(SearchResult(
                id=doc_id,
                text=doc["text"],
                score=float(similarity),
                metadata=doc["metadata"]
            ))
        
        return sorted(results, key=lambda x: x.score, reverse=True)[:top_k]
    
    async def delete_index(self):
        self.documents.clear()
    
    async def health_check(self) -> bool:
        return self.is_connected
