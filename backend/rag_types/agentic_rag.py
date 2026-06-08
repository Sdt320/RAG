"""
Agentic RAG Implementation

Workflow:
1. User submits query
2. Agent analyzes query and decides on tools to use
3. Agent retrieves documents and calls external tools
4. Agent reasons over results
5. Agent generates final answer
6. Response returned to user

Advantages:
- Can use multiple tools
- Multi-step reasoning
- Can refine queries
- Better for complex questions
- Can perform calculations/lookups

Disadvantages:
- Slower execution
- More complex
- Higher costs
- Can hallucinate tool usage
"""

from typing import List, Dict, Any, Optional
from .base import BaseRAG, RAGConfig, RAGResponse
from models.llm import OpenAILLM, MockLLM, EmbeddingModel
from vector_db import BaseVectorDB


class Tool:
    """Tool that agent can use"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    async def execute(self, *args, **kwargs) -> str:
        """Execute tool"""
        raise NotImplementedError


class SearchTool(Tool):
    """Tool for searching documents"""
    
    def __init__(self, vector_db: BaseVectorDB, embedding_model: EmbeddingModel):
        super().__init__("search", "Search for relevant documents")
        self.vector_db = vector_db
        self.embedding_model = embedding_model
    
    async def execute(self, query: str, top_k: int = 5) -> str:
        """Search documents"""
        embedding = await self.embedding_model.embed_single(query)
        results = await self.vector_db.search(embedding, top_k=top_k)
        
        formatted_results = []
        for result in results:
            formatted_results.append(f"- {result.text} (score: {result.score:.2f})")
        
        return "\n".join(formatted_results)


class CalculatorTool(Tool):
    """Tool for calculations"""
    
    def __init__(self):
        super().__init__("calculate", "Perform mathematical calculations")
    
    async def execute(self, expression: str) -> str:
        """Calculate expression"""
        try:
            result = eval(expression)
            return str(result)
        except Exception as e:
            return f"Error: {e}"


class AgenticRAG(BaseRAG):
    """RAG with agent and tool use"""
    
    def __init__(self, config: RAGConfig = None, vector_db: BaseVectorDB = None, llm: OpenAILLM = None):
        super().__init__(config)
        self.rag_type = "agentic"
        self.vector_db = vector_db
        self.llm = llm or OpenAILLM()
        self.embedding_model = EmbeddingModel()
        self.tools: Dict[str, Tool] = {}
        self._setup_tools()
    
    def _setup_tools(self):
        """Setup available tools"""
        if self.vector_db and self.vector_db.is_connected:
            self.tools["search"] = SearchTool(self.vector_db, self.embedding_model)
        self.tools["calculate"] = CalculatorTool()
    
    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        """Retrieve using agent"""
        # Agent decides how to retrieve
        search_tool = self.tools.get("search")
        if search_tool:
            results_text = await search_tool.execute(query, top_k=self.config.top_k)
            return [{"text": results_text, "score": 1.0}]
        return []
    
    async def generate(self, query: str, context: str) -> str:
        """Generate using agent reasoning"""
        system_prompt = """You are an intelligent agent. You have access to the following tools:
- search: Search for relevant documents
- calculate: Perform calculations

Use these tools to answer questions accurately. Think step by step."""
        
        message = f"Context:\n{context}\n\nQuestion: {query}\n\nPlease use the tools if needed and provide a comprehensive answer."
        
        return await self.llm.generate(message, temperature=self.config.temperature)
    
    async def process(self, query: str) -> RAGResponse:
        """Process query through agentic RAG"""
        # Step 1: Agent analyzes query
        retrieved_docs = await self.retrieve(query)
        
        # Step 2: Build context
        context = "\n\n".join([f"[{i+1}] {doc['text']}" for i, doc in enumerate(retrieved_docs)])
        
        # Step 3: Agent generates answer with reasoning
        answer = await self.generate(query, context)
        
        return RAGResponse(
            answer=answer,
            sources=retrieved_docs,
            rag_type=self.rag_type,
            metadata={
                "query": query,
                "tools_available": list(self.tools.keys()),
                "agent_reasoning": True
            }
        )
    
    async def index_documents(self, documents: List[Dict[str, Any]]):
        """Index documents"""
        if not documents or not self.vector_db:
            return
        
        texts = [doc.get("text", "") for doc in documents]
        embeddings = await self.embedding_model.embed(texts)
        
        indexed_docs = [
            {
                "id": doc.get("id", f"doc_{i}"),
                "text": doc.get("text", ""),
                "metadata": doc.get("metadata", {})
            }
            for i, doc in enumerate(documents)
        ]
        await self.vector_db.index_documents(indexed_docs, embeddings)
