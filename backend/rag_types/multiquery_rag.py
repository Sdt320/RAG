"""
Multi-Query RAG Implementation

Workflow:
1. User submits query
2. Query is expanded into multiple perspectives
3. Each variant is retrieved separately
4. Results are deduplicated and re-ranked
5. Top results are fused
6. Answer generated from fused context
7. Response returned

Advantages:
- Better coverage of query intent
- Handles diverse phrasing
- More robust retrievals
- Better for ambiguous queries

Disadvantages:
- Higher latency (multiple retrievals)
- Increased API calls
- More complex result fusion
- Higher costs
"""

from typing import List, Dict, Any
from .base import BaseRAG, RAGConfig, RAGResponse
from models.llm import OpenAILLM, MockLLM, EmbeddingModel
from vector_db import BaseVectorDB


class MultiQueryRAG(BaseRAG):
    """RAG with query expansion and result fusion"""
    
    def __init__(self, config: RAGConfig = None, vector_db: BaseVectorDB = None, llm: OpenAILLM = None):
        super().__init__(config)
        self.rag_type = "multiquery"
        self.vector_db = vector_db
        self.llm = llm or OpenAILLM()
        self.embedding_model = EmbeddingModel()
        self.documents = {}
        self.num_query_variants = 3
    
    async def _generate_query_variants(self, query: str) -> List[str]:
        """Generate different phrasings of the query"""
        variants_prompt = f"""Generate {self.num_query_variants} different phrasings of this query that capture different angles:

Query: {query}

Output {self.num_query_variants} phrasings, one per line:"""
        
        response = await self.llm.generate(variants_prompt)
        variants = [line.strip() for line in response.strip().split("\n") if line.strip()]
        variants = variants[:self.num_query_variants]
        
        # Ensure we have the original query too
        variants.append(query)
        return list(set(variants))[:self.num_query_variants]
    
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve using multi-query approach"""
        # Step 1: Generate query variants
        query_variants = await self._generate_query_variants(query)
        
        # Step 2: Retrieve for each variant
        all_results = {}
        for variant in query_variants:
            variant_embedding = await self.embedding_model.embed_single(variant)
            if self.vector_db and self.vector_db.is_connected:
                results = await self.vector_db.search(variant_embedding, top_k=self.config.top_k)
                
                for result in results:
                    if result.id not in all_results:
                        all_results[result.id] = {
                            "text": result.text,
                            "score": 0,
                            "id": result.id,
                            "metadata": result.metadata or {},
                            "appearances": 0
                        }
                    all_results[result.id]["score"] += result.score
                    all_results[result.id]["appearances"] += 1
        
        # Step 3: Rerank combined results
        reranked = list(all_results.values())
        for result in reranked:
            # Average score and weight by appearances
            result["score"] = result["score"] / result["appearances"] + (result["appearances"] * 0.1)
        
        return sorted(reranked, key=lambda x: x["score"], reverse=True)[:self.config.top_k]
    
    async def generate(self, query: str, context: str) -> str:
        """Generate answer from fused context"""
        prompt = f"""Based on the fused context from multiple query perspectives, provide a comprehensive answer.

Context:
{context}

Question: {query}

Answer:"""
        
        return await self.llm.generate(prompt, temperature=self.config.temperature)
    
    async def process(self, query: str) -> RAGResponse:
        """Process query using multi-query approach"""
        # Step 1: Get query variants
        query_variants = await self._generate_query_variants(query)
        
        # Step 2: Multi-query retrieval
        retrieved_docs = await self.retrieve(query)
        
        # Step 3: Build fused context
        context = "\n\n".join([f"[{i+1}] {doc['text']}" for i, doc in enumerate(retrieved_docs)])
        
        # Step 4: Generate
        answer = await self.generate(query, context)
        
        return RAGResponse(
            answer=answer,
            sources=retrieved_docs,
            rag_type=self.rag_type,
            metadata={
                "query": query,
                "query_variants": query_variants,
                "num_variants": len(query_variants),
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
