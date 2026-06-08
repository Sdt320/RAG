"""
Pinecone Vector Database Implementation
"""

import pinecone
from typing import List, Dict, Any, Optional
from .base import BaseVectorDB, SearchResult


class PineconeVectorDB(BaseVectorDB):
    """Pinecone vector database implementation"""
    
    def __init__(self, api_key: str, host: str = "", port: int = 0, **kwargs):
        super().__init__(api_key, host, port)
        self.index_name = kwargs.get("index_name", "rag-system")
        self.index = None
    
    async def connect(self):
        """Connect to Pinecone"""
        try:
            pinecone.init(api_key=self.api_key, environment=self.host or "gcp-starter")
            if self.index_name in pinecone.list_indexes():
                self.index = pinecone.Index(self.index_name)
            self.is_connected = True
        except Exception as e:
            print(f"Failed to connect to Pinecone: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from Pinecone"""
        self.index = None
        self.is_connected = False
    
    async def index_documents(self, documents: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Index documents in Pinecone"""
        if not self.index:
            raise RuntimeError("Not connected to Pinecone")
        
        vectors = []
        for doc, embedding in zip(documents, embeddings):
            vectors.append({
                "id": doc.get("id", ""),
                "values": embedding,
                "metadata": {
                    "text": doc.get("text", ""),
                    **doc.get("metadata", {})
                }
            })
        
        self.index.upsert(vectors=vectors)
    
    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[SearchResult]:
        """Search in Pinecone"""
        if not self.index:
            raise RuntimeError("Not connected to Pinecone")
        
        results = self.index.query(
            query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        
        search_results = []
        for match in results["matches"]:
            search_results.append(SearchResult(
                id=match["id"],
                text=match["metadata"].get("text", ""),
                score=float(match["score"]),
                metadata={k: v for k, v in match["metadata"].items() if k != "text"}
            ))
        
        return search_results
    
    async def delete_index(self):
        """Delete Pinecone index"""
        try:
            pinecone.delete_index(self.index_name)
        except:
            pass
    
    async def health_check(self) -> bool:
        """Check Pinecone health"""
        try:
            return self.is_connected and self.index is not None
        except:
            return False
