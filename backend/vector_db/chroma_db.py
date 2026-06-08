"""
Chroma Vector Database Implementation
"""

import chromadb
from typing import List, Dict, Any, Optional
from .base import BaseVectorDB, SearchResult


class ChromaVectorDB(BaseVectorDB):
    """Chroma vector database implementation"""
    
    def __init__(self, api_key: Optional[str] = None, host: str = "localhost", port: int = 8000, **kwargs):
        super().__init__(api_key, host, port)
        self.client = None
        self.collection = None
        self.collection_name = kwargs.get("collection_name", "rag_system")
    
    async def connect(self):
        """Connect to Chroma"""
        try:
            # For local Chroma
            self.client = chromadb.Client()
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            self.is_connected = True
        except Exception as e:
            print(f"Failed to connect to Chroma: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from Chroma"""
        if self.client:
            self.client = None
        self.is_connected = False
    
    async def index_documents(self, documents: List[Dict[str, Any]], embeddings: List[List[float]]):
        """Index documents in Chroma"""
        if not self.collection:
            raise RuntimeError("Not connected to Chroma")
        
        ids = [doc.get("id", f"doc_{i}") for i, doc in enumerate(documents)]
        metadatas = [doc.get("metadata", {}) for doc in documents]
        texts = [doc.get("text", "") for doc in documents]
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
    
    async def search(self, query_embedding: List[float], top_k: int = 5) -> List[SearchResult]:
        """Search in Chroma"""
        if not self.collection:
            raise RuntimeError("Not connected to Chroma")
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        search_results = []
        if results and results["ids"] and len(results["ids"]) > 0:
            for idx, doc_id in enumerate(results["ids"][0]):
                search_results.append(SearchResult(
                    id=doc_id,
                    text=results["documents"][0][idx] if results["documents"] else "",
                    score=float(results["distances"][0][idx]) if results["distances"] else 0.0,
                    metadata=results["metadatas"][0][idx] if results["metadatas"] else {}
                ))
        
        return search_results
    
    async def delete_index(self):
        """Delete collection"""
        if self.client and self.collection:
            self.client.delete_collection(name=self.collection_name)
            self.collection = None
    
    async def health_check(self) -> bool:
        """Check Chroma health"""
        try:
            return self.is_connected and self.collection is not None
        except:
            return False
