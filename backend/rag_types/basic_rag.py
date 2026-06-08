"""
Basic RAG Implementation

Workflow:
1. User submits query
2. Query is embedded
3. Vector DB retrieves top-K similar documents
4. LLM generates answer using retrieved context
5. Response returned to user

Advantages:
- Simple and fast
- Easy to understand and implement
- Low latency
- Good for straightforward QA tasks

Disadvantages:
- Limited reasoning capability
- No multi-step reasoning
- Cannot use external tools
- May miss complex context
"""

from typing import List, Dict, Any
from .base import BaseRAG, RAGConfig, RAGResponse
from models.llm import OpenAILLM, MockLLM, EmbeddingModel, MockEmbedding
from vector_db import VectorDBFactory, BaseVectorDB
from config import settings


class BasicRAG(BaseRAG):
    """Simple RAG with basic retrieval and generation"""
    
    def __init__(self, config: RAGConfig = None, vector_db: BaseVectorDB = None, llm: OpenAILLM = None):
        super().__init__(config)
        self.rag_type = "basic"
        self.vector_db = vector_db
        self.llm = llm or OpenAILLM()
        self.embedding_model = EmbeddingModel() if not isinstance(llm, MockLLM) else MockEmbedding()
        self.documents = {}
    
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve relevant documents using semantic search"""
        # Embed query
        query_embedding = await self.embedding_model.embed_single(query)
        
        # Search vector DB
        if self.vector_db and self.vector_db.is_connected:
            results = await self.vector_db.search(query_embedding, top_k=self.config.top_k)
            return [
                {
                    "text": result.text,
                    "score": result.score,
                    "id": result.id,
                    "metadata": result.metadata or {}
                }
                for result in results
            ]
        return []
    
    async def generate(self, query: str, context: str) -> str:
        """Generate answer using LLM"""
        prompt = f"""Based on the following context, answer the question accurately.

Context:
{context}

Question: {query}

Answer:"""
        
        return await self.llm.generate(prompt, temperature=self.config.temperature)
    
    async def process(self, query: str) -> RAGResponse:
        """Process query through basic RAG pipeline"""
        # Step 1: Retrieve
        retrieved_docs = await self.retrieve(query)
        
        # Step 2: Build context
        context = "\n\n".join([f"[{i+1}] {doc['text']}" for i, doc in enumerate(retrieved_docs)])
        
        # Step 3: Generate
        answer = await self.generate(query, context)
        
        # Step 4: Return response
        return RAGResponse(
            answer=answer,
            sources=retrieved_docs,
            rag_type=self.rag_type,
            metadata={
                "query": query,
                "num_sources": len(retrieved_docs),
                "context_length": len(context)
            }
        )
    
    async def index_documents(self, documents: List[Dict[str, Any]]):
        """Index documents for retrieval"""
        if not documents:
            return
        
        # Store documents
        for i, doc in enumerate(documents):
            doc_id = doc.get("id", f"doc_{i}")
            self.documents[doc_id] = doc
        
        # Extract texts and embed
        texts = [doc.get("text", "") for doc in documents]
        embeddings = await self.embedding_model.embed(texts)
        
        # Index in vector DB
        if self.vector_db and self.vector_db.is_connected:
            indexed_docs = [
                {
                    "id": doc.get("id", f"doc_{i}"),
                    "text": doc.get("text", ""),
                    "metadata": doc.get("metadata", {})
                }
                for i, doc in enumerate(documents)
            ]
            await self.vector_db.index_documents(indexed_docs, embeddings)
