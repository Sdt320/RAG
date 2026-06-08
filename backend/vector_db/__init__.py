"""Vector database factory and utilities"""

from typing import Optional
from .base import BaseVectorDB, MockVectorDB
from .chroma_db import ChromaVectorDB
from .pinecone_db import PineconeVectorDB


class VectorDBFactory:
    """Factory for creating vector database instances"""
    
    _db_classes = {
        "chroma": ChromaVectorDB,
        "pinecone": PineconeVectorDB,
        "mock": MockVectorDB,
    }
    
    @classmethod
    def create(
        cls,
        db_type: str,
        api_key: Optional[str] = None,
        host: str = "localhost",
        port: int = 6333,
        **kwargs
    ) -> BaseVectorDB:
        """Create a vector database instance"""
        db_class = cls._db_classes.get(db_type.lower())
        if not db_class:
            raise ValueError(f"Unknown database type: {db_type}")
        
        return db_class(api_key=api_key, host=host, port=port, **kwargs)
