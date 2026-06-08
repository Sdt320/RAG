"""
Embedding models
"""

from typing import List
from config import settings


class EmbeddingService:
    """Service for managing embeddings"""
    
    def __init__(self, model: str = None):
        self.model = model or settings.EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION
    
    async def get_embedding(self, text: str) -> List[float]:
        """Get embedding for text"""
        # This will use OpenAI embeddings
        from models.llm import EmbeddingModel
        
        embedding_model = EmbeddingModel(self.model)
        return await embedding_model.embed_single(text)
    
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts"""
        from models.llm import EmbeddingModel
        
        embedding_model = EmbeddingModel(self.model)
        return await embedding_model.embed(texts)
