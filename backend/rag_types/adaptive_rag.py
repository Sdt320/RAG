"""
Adaptive RAG Implementation

Workflow:
1. User submits query
2. Query is analyzed to determine type (simple/complex/structured)
3. Based on type, choose retrieval strategy (keyword/semantic/hybrid)
4. Route to appropriate domain handler
5. Generate domain-specific answer
6. Response returned

Advantages:
- Adapts to query type
- Better domain handling
- Optimal retrieval strategy per query
- More accurate for diverse queries

Disadvantages:
- More complex routing logic
- Requires domain configuration
- Higher latency for routing
"""

from typing import List, Dict, Any
from enum import Enum
from .base import BaseRAG, RAGConfig, RAGResponse
from models.llm import OpenAILLM, MockLLM, EmbeddingModel
from vector_db import BaseVectorDB


class QueryType(Enum):
    """Types of queries"""
    SIMPLE = "simple"
    COMPLEX = "complex"
    STRUCTURED = "structured"
    REASONING = "reasoning"


class RetrievalStrategy(Enum):
    """Retrieval strategies"""
    SEMANTIC = "semantic"
    KEYWORD = "keyword"
    HYBRID = "hybrid"
    DENSE = "dense"


class AdaptiveRAG(BaseRAG):
    """RAG that adapts strategy based on query"""
    
    def __init__(self, config: RAGConfig = None, vector_db: BaseVectorDB = None, llm: OpenAILLM = None):
        super().__init__(config)
        self.rag_type = "adaptive"
        self.vector_db = vector_db
        self.llm = llm or OpenAILLM()
        self.embedding_model = EmbeddingModel()
        self.documents = {}
    
    async def _classify_query(self, query: str) -> QueryType:
        """Classify query type"""
        classification_prompt = f"""Classify this query into one of: simple, complex, structured, reasoning

Query: {query}

Classification (one word):"""
        
        response = await self.llm.generate(classification_prompt)
        response_lower = response.lower().strip()
        
        for query_type in QueryType:
            if query_type.value in response_lower:
                return query_type
        return QueryType.SIMPLE
    
    async def _choose_retrieval_strategy(self, query_type: QueryType) -> RetrievalStrategy:
        """Choose retrieval strategy based on query type"""
        strategy_map = {
            QueryType.SIMPLE: RetrievalStrategy.SEMANTIC,
            QueryType.COMPLEX: RetrievalStrategy.HYBRID,
            QueryType.STRUCTURED: RetrievalStrategy.KEYWORD,
            QueryType.REASONING: RetrievalStrategy.DENSE,
        }
        return strategy_map.get(query_type, RetrievalStrategy.SEMANTIC)
    
    async def retrieve(self, query: str, strategy: RetrievalStrategy = None) -> List[Dict[str, Any]]:
        """Retrieve with adaptive strategy"""
        if not strategy:
            query_type = await self._classify_query(query)
            strategy = await self._choose_retrieval_strategy(query_type)
        
        if strategy == RetrievalStrategy.SEMANTIC or strategy == RetrievalStrategy.DENSE:
            # Semantic search
            query_embedding = await self.embedding_model.embed_single(query)
            if self.vector_db and self.vector_db.is_connected:
                results = await self.vector_db.search(query_embedding, top_k=self.config.top_k)
                return [
                    {
                        "text": result.text,
                        "score": result.score,
                        "id": result.id,
                        "strategy": strategy.value
                    }
                    for result in results
                ]
        
        elif strategy == RetrievalStrategy.KEYWORD:
            # Keyword search
            keywords = query.split()
            results = []
            for doc_id, doc in self.documents.items():
                text = doc.get("text", "").lower()
                score = sum(1 for kw in keywords if kw.lower() in text)
                if score > 0:
                    results.append({
                        "text": doc["text"],
                        "score": score / len(keywords),
                        "id": doc_id,
                        "strategy": strategy.value
                    })
            return sorted(results, key=lambda x: x["score"], reverse=True)[:self.config.top_k]
        
        elif strategy == RetrievalStrategy.HYBRID:
            # Hybrid search - combine semantic and keyword
            semantic_results = await self.retrieve(query, RetrievalStrategy.SEMANTIC)
            keyword_results = await self.retrieve(query, RetrievalStrategy.KEYWORD)
            
            # Combine and deduplicate
            combined = {}
            for doc in semantic_results:
                combined[doc["id"]] = doc
                combined[doc["id"]]["hybrid_score"] = doc["score"]
            
            for doc in keyword_results:
                if doc["id"] in combined:
                    combined[doc["id"]]["hybrid_score"] = (combined[doc["id"]]["score"] + doc["score"]) / 2
                else:
                    combined[doc["id"]] = doc
                    combined[doc["id"]]["hybrid_score"] = doc["score"]
            
            results = list(combined.values())
            return sorted(results, key=lambda x: x.get("hybrid_score", 0), reverse=True)[:self.config.top_k]
        
        return []
    
    async def generate(self, query: str, context: str) -> str:
        """Generate answer"""
        prompt = f"""Based on the context and query type, provide an accurate answer.

Context:
{context}

Question: {query}

Answer:"""
        
        return await self.llm.generate(prompt, temperature=self.config.temperature)
    
    async def process(self, query: str) -> RAGResponse:
        """Process query adaptively"""
        # Step 1: Classify query
        query_type = await self._classify_query(query)
        strategy = await self._choose_retrieval_strategy(query_type)
        
        # Step 2: Adaptive retrieval
        retrieved_docs = await self.retrieve(query, strategy)
        
        # Step 3: Build context
        context = "\n\n".join([f"[{i+1}] {doc['text']}" for i, doc in enumerate(retrieved_docs)])
        
        # Step 4: Generate
        answer = await self.generate(query, context)
        
        return RAGResponse(
            answer=answer,
            sources=retrieved_docs,
            rag_type=self.rag_type,
            metadata={
                "query": query,
                "query_type": query_type.value,
                "retrieval_strategy": strategy.value,
                "num_sources": len(retrieved_docs)
            }
        )
    
    async def index_documents(self, documents: List[Dict[str, Any]]):
        """Index documents"""
        if not documents:
            return
        
        for i, doc in enumerate(documents):
            doc_id = doc.get("id", f"doc_{i}")
            self.documents[doc_id] = doc
        
        texts = [doc.get("text", "") for doc in documents]
        embeddings = await self.embedding_model.embed(texts)
        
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
