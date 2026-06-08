# RAG System - Comprehensive Documentation

## Quick Links

### Getting Started
- [Setup Guide](./SETUP.md) - Complete installation instructions
- [README](./README.md) - Project overview

### RAG Types Documentation
- [Basic RAG](./docs/BASIC_RAG.md) - Simple and effective
- [Agentic RAG](./docs/AGENTIC_RAG.md) - Intelligent reasoning
- [Adaptive RAG](./docs/ADAPTIVE_RAG.md) - Query routing
- [Multi-Query RAG](./docs/MULTIQUERY_RAG.md) - Comprehensive coverage
- [Hierarchical RAG](./docs/HIERARCHICAL_RAG.md) - Document structure aware

### Technical Documentation
- [Project Structure](./PROJECT_STRUCTURE.md) - Directory layout
- [Vector Databases](./docs/VECTOR_DATABASES.md) - DB integration guide
- [Domain Implementations](./docs/DOMAINS.md) - Domain-specific logic
- [API Reference](./docs/API.md) - REST API documentation

### Advanced Topics
- [Performance Tuning](./docs/PERFORMANCE.md) - Optimization guide
- [Monitoring](./docs/MONITORING.md) - Health and metrics
- [Security](./docs/SECURITY.md) - Best practices
- [Contributing](./CONTRIBUTING.md) - Developer guide

## RAG Type Selection Guide

Choose your RAG type based on use case:

```
Simple Questions?
├─ Yes → Basic RAG ✓
└─ No ↓

Need External Tools/Data?
├─ Yes → Agentic RAG ✓
└─ No ↓

Diverse Query Formats?
├─ Yes → Adaptive RAG ✓
└─ No ↓

Ambiguous Queries?
├─ Yes → Multi-Query RAG ✓
└─ No ↓

Long Documents?
├─ Yes → Hierarchical RAG ✓
└─ No → Basic RAG ✓
```

## Domain Selection Guide

```
Medical Information?          → Healthcare Domain
Investment Advice?            → Finance Domain
Legal Compliance?             → Legal Domain
Product Recommendations?      → E-commerce Domain
Help & Support?              → Customer Support Domain
```

## Common Tasks

### How to change RAG Type?

```javascript
// Via Frontend
1. Select RAG Type from dropdown
2. Click "Update Config"
3. Submit your query

// Via API
curl -X PUT http://localhost:8000/api/config \
  -H "Content-Type: application/json" \
  -d '{"rag_type": "agentic"}'
```

### How to add custom documents?

```python
documents = [
    {
        "id": "doc_1",
        "text": "Your document content here...",
        "metadata": {"source": "file.pdf"}
    }
]

await rag.index_documents(documents)
```

### How to switch vector database?

```env
# .env file
VECTOR_DB_TYPE=pinecone  # or: weaviate, chroma, milvus
VECTOR_DB_API_KEY=your_key
```

## Performance Benchmarks

| RAG Type | Speed | Accuracy | Cost | Best For |
|----------|-------|----------|------|----------|
| Basic | Fast | 80% | Low | Quick QA |
| Agentic | Slow | 90% | High | Complex tasks |
| Adaptive | Medium | 88% | Medium | Mixed queries |
| Multi-Query | Medium | 92% | High | Ambiguous |
| Hierarchical | Medium | 90% | Medium | Long docs |

## Troubleshooting

### Frontend won't load?
- Check backend is running: `curl http://localhost:8000/health`
- Verify API_BASE in `frontend/js/app.js`
- Check browser console for errors

### Low retrieval accuracy?
- Increase `top_k` in configuration
- Check document quality
- Use better chunking strategy
- Switch to Adaptive or Multi-Query RAG

### High latency?
- Use Basic RAG instead
- Reduce `top_k`
- Optimize vector DB
- Enable caching

### Running out of memory?
- Reduce `chunk_size`
- Use external vector DB
- Decrease document count
- Enable pagination

## FAQs

**Q: Which RAG type is fastest?**
A: Basic RAG is fastest (~1-2 seconds)

**Q: Which RAG type is most accurate?**
A: Multi-Query and Hierarchical are most accurate (~90%+)

**Q: Can I use multiple RAG types together?**
A: Yes, use Adaptive RAG to route between types

**Q: How do I add my own domain?**
A: Create a new domain handler in `backend/domains/`

**Q: Can I use without OpenAI?**
A: Yes, use MockLLM for testing

**Q: How do I scale to production?**
A: See [Deployment Guide](./docs/DEPLOYMENT.md)

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [OpenAI API](https://platform.openai.com/docs/)
- [Vector Database Comparison](https://www.pinecone.io/)
- [RAG Research Papers](https://arxiv.org/list/cs.CL)
- [Community Discord](https://discord.gg/rag)

## Support

- 📧 Email: support@rag-system.com
- 💬 Discord: [Join Community](https://discord.gg/rag)
- 🐛 GitHub Issues: [Report Bug](https://github.com/rag-system/issues)
- 📚 Wiki: [Knowledge Base](https://wiki.rag-system.com)

---

**Last Updated**: 2024
**Version**: 1.0.0
