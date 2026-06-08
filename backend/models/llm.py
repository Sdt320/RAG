"""
LLM Interface and OpenAI Implementation
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
import openai
from config import settings


class BaseLLM(ABC):
    """Abstract base class for LLMs"""
    
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate response from prompt"""
        pass
    
    @abstractmethod
    async def generate_with_context(self, context: str, question: str, **kwargs) -> str:
        """Generate response with context"""
        pass


class OpenAILLM(BaseLLM):
    """OpenAI LLM implementation"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo", temperature: float = 0.7):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model or settings.LLM_MODEL
        self.temperature = temperature or settings.LLM_TEMPERATURE
        openai.api_key = self.api_key
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate response"""
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=kwargs.get("temperature", self.temperature),
                max_tokens=kwargs.get("max_tokens", settings.LLM_MAX_TOKENS)
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating response: {e}"
    
    async def generate_with_context(self, context: str, question: str, **kwargs) -> str:
        """Generate response with context"""
        system_prompt = """You are a helpful assistant. Use the provided context to answer questions accurately.
        
Context:
{context}

Question:
{question}

Answer:""".format(context=context, question=question)
        
        return await self.generate(system_prompt, **kwargs)


class MockLLM(BaseLLM):
    """Mock LLM for testing"""
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate mock response"""
        return f"Mock response to: {prompt[:50]}..."
    
    async def generate_with_context(self, context: str, question: str, **kwargs) -> str:
        """Generate mock response with context"""
        return f"Mock response based on context to question: {question[:50]}..."


class EmbeddingModel:
    """Embedding model for creating document embeddings"""
    
    def __init__(self, model: str = "text-embedding-3-small"):
        self.model = model or settings.EMBEDDING_MODEL
        openai.api_key = settings.OPENAI_API_KEY
    
    async def embed(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for texts"""
        try:
            response = openai.Embedding.create(
                model=self.model,
                input=texts
            )
            return [item["embedding"] for item in response["data"]]
        except Exception as e:
            print(f"Error creating embeddings: {e}")
            raise
    
    async def embed_single(self, text: str) -> List[float]:
        """Create embedding for single text"""
        embeddings = await self.embed([text])
        return embeddings[0] if embeddings else []


class MockEmbedding:
    """Mock embedding model for testing"""
    
    async def embed(self, texts: List[str]) -> List[List[float]]:
        """Create mock embeddings"""
        import hashlib
        embeddings = []
        for text in texts:
            # Create consistent "embedding" from text hash
            hash_value = hashlib.md5(text.encode()).hexdigest()
            embedding = [int(hash_value[i:i+2], 16) / 256.0 for i in range(0, 32, 2)]
            embeddings.append(embedding)
        return embeddings
    
    async def embed_single(self, text: str) -> List[float]:
        """Create mock embedding for single text"""
        embeddings = await self.embed([text])
        return embeddings[0] if embeddings else []
