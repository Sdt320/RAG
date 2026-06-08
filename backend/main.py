"""
Main FastAPI backend server
"""

import asyncio
from fastapi import FastAPI, HTTPException, WebSocket, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from config import settings
from rag_types import RAGFactory, RAGConfig, RAGResponse
from domains import DomainFactory
from models import OpenAILLM, MockLLM
from vector_db import VectorDBFactory

# Create FastAPI app
app = FastAPI(
    title="RAG System API",
    description="Comprehensive RAG Implementation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
rag_instance = None
vector_db_instance = None
llm_instance = None


# Pydantic models
class QueryRequest(BaseModel):
    """Query request model"""
    query: str
    rag_type: Optional[str] = "basic"
    domain: Optional[str] = "general"
    top_k: Optional[int] = 5


class DocumentUpload(BaseModel):
    """Document upload model"""
    documents: List[Dict[str, Any]]
    domain: Optional[str] = "general"


class ConfigUpdate(BaseModel):
    """Configuration update model"""
    vector_db_type: Optional[str] = None
    rag_type: Optional[str] = None
    domain: Optional[str] = None
    top_k: Optional[int] = None


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    global rag_instance, vector_db_instance, llm_instance
    
    try:
        # Initialize vector DB
        vector_db_instance = VectorDBFactory.create(
            settings.VECTOR_DB_TYPE,
            api_key=settings.VECTOR_DB_API_KEY,
            host=settings.VECTOR_DB_HOST,
            port=settings.VECTOR_DB_PORT,
            collection_name=settings.VECTOR_DB_NAME
        )
        await vector_db_instance.connect()
        
        # Initialize LLM
        if settings.OPENAI_API_KEY:
            llm_instance = OpenAILLM()
        else:
            llm_instance = MockLLM()
        
        # Initialize RAG
        config = RAGConfig(
            top_k=settings.RETRIEVAL_TOP_K,
            chunk_size=settings.CHUNK_SIZE,
            domain=settings.DOMAIN
        )
        rag_instance = RAGFactory.create(
            settings.RAG_TYPE,
            config=config,
            vector_db=vector_db_instance,
            llm=llm_instance
        )
        
        print("✅ RAG System initialized")
        print(f"   RAG Type: {settings.RAG_TYPE}")
        print(f"   Domain: {settings.DOMAIN}")
        print(f"   Vector DB: {settings.VECTOR_DB_TYPE}")
        
    except Exception as e:
        print(f"❌ Failed to initialize RAG System: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    global vector_db_instance
    
    if vector_db_instance and vector_db_instance.is_connected:
        await vector_db_instance.disconnect()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "RAG System API",
        "version": "1.0.0",
        "status": "running",
        "rag_types": ["basic", "agentic", "adaptive", "multiquery", "hierarchical"],
        "domains": ["healthcare", "finance", "legal", "ecommerce", "customer_support"]
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    db_healthy = await vector_db_instance.health_check() if vector_db_instance else False
    return {
        "status": "healthy",
        "rag_system": "running",
        "vector_db": "connected" if db_healthy else "disconnected"
    }


@app.post("/api/query")
async def process_query(request: QueryRequest):
    """Process a query"""
    try:
        global rag_instance
        
        if not rag_instance:
            raise HTTPException(status_code=500, detail="RAG system not initialized")
        
        # Process query
        response: RAGResponse = await rag_instance.process(request.query)
        
        return {
            "success": True,
            "answer": response.answer,
            "rag_type": response.rag_type,
            "sources": response.sources,
            "metadata": response.metadata or {}
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/index-documents")
async def index_documents(request: DocumentUpload):
    """Index documents"""
    try:
        global rag_instance
        
        if not rag_instance:
            raise HTTPException(status_code=500, detail="RAG system not initialized")
        
        await rag_instance.index_documents(request.documents)
        
        return {
            "success": True,
            "message": f"Indexed {len(request.documents)} documents",
            "domain": request.domain
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/config")
async def update_config(request: ConfigUpdate):
    """Update configuration"""
    try:
        global rag_instance, vector_db_instance, llm_instance
        
        # Update RAG type if specified
        if request.rag_type:
            settings.RAG_TYPE = request.rag_type
            config = RAGConfig(top_k=request.top_k or settings.RETRIEVAL_TOP_K)
            rag_instance = RAGFactory.create(
                request.rag_type,
                config=config,
                vector_db=vector_db_instance,
                llm=llm_instance
            )
        
        # Update domain if specified
        if request.domain:
            settings.DOMAIN = request.domain
        
        # Update top_k if specified
        if request.top_k:
            settings.RETRIEVAL_TOP_K = request.top_k
        
        return {
            "success": True,
            "message": "Configuration updated",
            "current_config": {
                "rag_type": settings.RAG_TYPE,
                "domain": settings.DOMAIN,
                "vector_db": settings.VECTOR_DB_TYPE,
                "top_k": settings.RETRIEVAL_TOP_K
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    return {
        "rag_type": settings.RAG_TYPE,
        "domain": settings.DOMAIN,
        "vector_db": settings.VECTOR_DB_TYPE,
        "top_k": settings.RETRIEVAL_TOP_K,
        "chunk_size": settings.CHUNK_SIZE,
        "available_rag_types": ["basic", "agentic", "adaptive", "multiquery", "hierarchical"],
        "available_domains": ["healthcare", "finance", "legal", "ecommerce", "customer_support"]
    }


@app.get("/api/rag-types")
async def get_rag_types():
    """Get available RAG types"""
    return {
        "types": {
            "basic": {
                "name": "Basic RAG",
                "description": "Simple retrieval + generation",
                "advantages": ["Fast", "Simple", "Effective for QA"],
                "disadvantages": ["Limited reasoning", "No tool use"]
            },
            "agentic": {
                "name": "Agentic RAG",
                "description": "Agent with tools and reasoning",
                "advantages": ["Multi-step reasoning", "Tool use", "Complex tasks"],
                "disadvantages": ["Slower", "More complex", "Higher cost"]
            },
            "adaptive": {
                "name": "Adaptive RAG",
                "description": "Query-based routing",
                "advantages": ["Intelligent routing", "Domain aware", "Optimal strategy"],
                "disadvantages": ["Complex logic", "Configuration needed"]
            },
            "multiquery": {
                "name": "Multi-Query RAG",
                "description": "Query expansion and fusion",
                "advantages": ["Better coverage", "Diverse queries", "Result fusion"],
                "disadvantages": ["Higher latency", "More API calls"]
            },
            "hierarchical": {
                "name": "Hierarchical RAG",
                "description": "Document hierarchy aware",
                "advantages": ["Long documents", "Better context", "Efficient"],
                "disadvantages": ["Complex indexing", "More memory"]
            }
        }
    }


@app.get("/api/domains")
async def get_domains():
    """Get available domains"""
    return {
        "domains": {
            "healthcare": {
                "name": "Healthcare",
                "description": "Medical QA and clinical information",
                "sample_query": "What are symptoms of Type 2 diabetes?"
            },
            "finance": {
                "name": "Finance",
                "description": "Investment analysis and portfolio advice",
                "sample_query": "How should I diversify my portfolio?"
            },
            "legal": {
                "name": "Legal",
                "description": "Contract analysis and compliance",
                "sample_query": "What is GDPR compliance?"
            },
            "ecommerce": {
                "name": "E-commerce",
                "description": "Product search and recommendations",
                "sample_query": "Find products similar to running shoes"
            },
            "customer_support": {
                "name": "Customer Support",
                "description": "Issue resolution and FAQ",
                "sample_query": "How do I reset my password?"
            }
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG
    )
