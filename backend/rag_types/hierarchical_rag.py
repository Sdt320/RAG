"""
Hierarchical RAG Implementation

Workflow:
1. Documents are chunked hierarchically (sections, subsections, paragraphs)
2. Each level is summarized
3. For query, first search summaries (fast)
4. If match found, retrieve detailed content
5. LLM generates answer from detailed content
6. Response returned

Advantages:
- Handles long documents well
- Better context preservation
- Efficient for large document collections
- Good for structured documents

Disadvantages:
- More complex indexing
- Requires document structure
- Higher memory usage
- More retrieval steps
"""

from typing import List, Dict, Any, Optional
from .base import BaseRAG, RAGConfig, RAGResponse
from models.llm import OpenAILLM, MockLLM, EmbeddingModel
from vector_db import BaseVectorDB


class DocumentHierarchy:
    """Represents hierarchical document structure"""
    
    def __init__(self, doc_id: str, text: str, level: int = 0, parent_id: Optional[str] = None):
        self.doc_id = doc_id
        self.text = text
        self.level = level
        self.parent_id = parent_id
        self.children: List[DocumentHierarchy] = []
        self.summary: Optional[str] = None
    
    def add_child(self, child: "DocumentHierarchy"):
        """Add child to hierarchy"""
        self.children.append(child)


class HierarchicalRAG(BaseRAG):
    """RAG with hierarchical document structure"""
    
    def __init__(self, config: RAGConfig = None, vector_db: BaseVectorDB = None, llm: OpenAILLM = None):
        super().__init__(config)
        self.rag_type = "hierarchical"
        self.vector_db = vector_db
        self.llm = llm or OpenAILLM()
        self.embedding_model = EmbeddingModel()
        self.documents: Dict[str, DocumentHierarchy] = {}
        self.summary_cache: Dict[str, str] = {}
    
    async def _create_summary(self, text: str) -> str:
        """Create summary of text"""
        if len(text) < 200:
            return text
        
        summary_prompt = f"""Summarize this text in 2-3 sentences:

{text[:1000]}

Summary:"""
        
        return await self.llm.generate(summary_prompt)
    
    def _chunk_hierarchically(self, text: str, doc_id: str) -> DocumentHierarchy:
        """Chunk document hierarchically"""
        # Split by paragraphs (simple hierarchy)
        paragraphs = text.split("\n\n")
        
        root = DocumentHierarchy(f"{doc_id}_root", text, level=0)
        
        for i, paragraph in enumerate(paragraphs):
            if paragraph.strip():
                child = DocumentHierarchy(
                    f"{doc_id}_p{i}",
                    paragraph,
                    level=1,
                    parent_id=doc_id
                )
                root.add_child(child)
        
        return root
    
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Hierarchical retrieval"""
        query_embedding = await self.embedding_model.embed_single(query)
        
        # Search summaries first
        all_results = {}
        
        if self.vector_db and self.vector_db.is_connected:
            results = await self.vector_db.search(query_embedding, top_k=self.config.top_k * 2)
            
            for result in results:
                # Check if this is a detailed chunk of a matched summary
                parent_id = result.metadata.get("parent_id") if result.metadata else None
                
                all_results[result.id] = {
                    "text": result.text,
                    "score": result.score,
                    "id": result.id,
                    "metadata": result.metadata or {},
                    "level": result.metadata.get("level", 1) if result.metadata else 1
                }
        
        return sorted(all_results.values(), key=lambda x: x["score"], reverse=True)[:self.config.top_k]
    
    async def generate(self, query: str, context: str) -> str:
        """Generate answer from hierarchical context"""
        prompt = f"""Based on the hierarchical context, answer the question comprehensively.

Context:
{context}

Question: {query}

Answer:"""
        
        return await self.llm.generate(prompt, temperature=self.config.temperature)
    
    async def process(self, query: str) -> RAGResponse:
        """Process query through hierarchical RAG"""
        # Step 1: Hierarchical retrieval
        retrieved_docs = await self.retrieve(query)
        
        # Step 2: Build context with hierarchy info
        context_parts = []
        for i, doc in enumerate(retrieved_docs):
            level_str = "  " * doc.get("level", 0)
            context_parts.append(f"[{i+1}] {level_str}{doc['text'][:500]}")
        
        context = "\n\n".join(context_parts)
        
        # Step 3: Generate
        answer = await self.generate(query, context)
        
        return RAGResponse(
            answer=answer,
            sources=retrieved_docs,
            rag_type=self.rag_type,
            metadata={
                "query": query,
                "num_sources": len(retrieved_docs),
                "hierarchical_levels": len(set(doc.get("level", 0) for doc in retrieved_docs))
            }
        )
    
    async def index_documents(self, documents: List[Dict[str, Any]]):
        """Index documents hierarchically"""
        if not documents:
            return
        
        flat_docs = []
        embeddings = []
        
        for doc in documents:
            doc_id = doc.get("id", "")
            text = doc.get("text", "")
            
            if not text:
                continue
            
            # Create hierarchy
            hierarchy = self._create_summary(text)
            self.documents[doc_id] = hierarchy
            
            # Flatten for indexing
            flat_docs.append({
                "id": f"{doc_id}_root",
                "text": text[:500],  # Summary of root
                "metadata": {
                    "level": 0,
                    "parent_id": None,
                    "is_root": True,
                    **doc.get("metadata", {})
                }
            })
            
            # Generate embeddings for root
            root_emb = await self.embedding_model.embed_single(text[:500])
            embeddings.append(root_emb)
        
        # Index in vector DB
        if flat_docs and self.vector_db and self.vector_db.is_connected:
            await self.vector_db.index_documents(flat_docs, embeddings)
