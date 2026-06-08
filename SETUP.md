# RAG System - Complete Setup Guide

## Prerequisites

- **Python**: 3.10 or higher
- **Node.js**: 16 or higher (optional, for development)
- **Docker**: Latest version (optional, for containerized setup)
- **Git**: For cloning repository

## Step 1: Environment Setup

### 1.1 Clone Repository
```bash
cd /workspaces/RAG
git clone https://github.com/your-org/rag-system.git
cd rag-system
```

### 1.2 Create Virtual Environment

**Using venv:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Using conda:**
```bash
conda create -n rag-system python=3.10
conda activate rag-system
```

### 1.3 Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` file with your configuration:

```env
# LLM Configuration
OPENAI_API_KEY=your_api_key_here
LLM_MODEL=gpt-3.5-turbo
LLM_TEMPERATURE=0.7

# Vector Database
VECTOR_DB_TYPE=chroma  # or: pinecone, weaviate, milvus
VECTOR_DB_API_KEY=your_key_here

# Backend
BACKEND_PORT=8000
DEBUG=false

# RAG Configuration
RAG_TYPE=basic
DOMAIN=healthcare
```

## Step 2: Backend Setup

### 2.1 Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2.2 Verify Installation

```bash
python -c "import fastapi, chromadb, openai; print('✅ All packages installed')"
```

### 2.3 Start Backend Server

```bash
python main.py
```

Expected output:
```
✅ RAG System initialized
   RAG Type: basic
   Domain: healthcare
   Vector DB: chroma

INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step 3: Frontend Setup

### 3.1 Open Frontend

Simply open `frontend/index.html` in your browser:
```bash
# Open directly
open frontend/index.html  # macOS
firefox frontend/index.html  # Linux
start frontend/index.html  # Windows
```

Or use a simple HTTP server:
```bash
python -m http.server 3000 --directory frontend
```

Then visit: `http://localhost:3000/frontend/index.html`

### 3.2 Configure Backend URL

Edit `frontend/js/app.js`:
```javascript
const API_BASE = 'http://localhost:8000/api';
```

## Step 4: Vector Database Setup

### 4.1 Using Chroma (Local - Recommended for Development)

```bash
# Chroma runs in-memory by default
# No additional setup needed
VECTOR_DB_TYPE=chroma
```

### 4.2 Using Pinecone (Cloud)

```bash
# Sign up at https://www.pinecone.io/
# Create index: rag-system (dimension: 1536)

VECTOR_DB_TYPE=pinecone
VECTOR_DB_API_KEY=your_pinecone_api_key
VECTOR_DB_HOST=gcp-starter  # Your environment
```

### 4.3 Using Weaviate (Self-hosted)

```bash
# Start Weaviate container
docker run -d \
  -p 8080:8080 \
  -p 50051:50051 \
  semitechnologies/weaviate:latest

VECTOR_DB_TYPE=weaviate
VECTOR_DB_HOST=localhost
VECTOR_DB_PORT=8080
```

## Step 5: Load Sample Data

### 5.1 Upload Healthcare Data

```bash
curl -X POST http://localhost:8000/api/index-documents \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      {
        "id": "health_001",
        "text": "Type 2 Diabetes: A chronic disease affecting glucose metabolism...",
        "metadata": {"domain": "healthcare", "type": "disease"}
      }
    ],
    "domain": "healthcare"
  }'
```

### 5.2 Test with Query

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is type 2 diabetes?",
    "rag_type": "basic",
    "domain": "healthcare"
  }'
```

## Step 6: Docker Setup (Optional)

### 6.1 Build and Run with Docker

```bash
docker-compose up -d
```

This starts:
- **Backend**: FastAPI on port 8000
- **Chroma**: Vector DB on port 8000
- **Frontend**: Served from container

### 6.2 Docker Compose File

See `docker-compose.yml` for configuration.

## Step 7: Verify Installation

### 7.1 Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "rag_system": "running",
  "vector_db": "connected"
}
```

### 7.2 API Status

```bash
curl http://localhost:8000/
```

Expected response:
```json
{
  "name": "RAG System API",
  "version": "1.0.0",
  "status": "running",
  "rag_types": ["basic", "agentic", "adaptive", "multiquery", "hierarchical"],
  "domains": ["healthcare", "finance", "legal", "ecommerce", "customer_support"]
}
```

## Step 8: Configuration & Testing

### 8.1 Access Web Interface

Open: `http://localhost:8000/frontend/index.html`

### 8.2 Test Different RAG Types

**Basic RAG:**
```
Query: "What are symptoms of diabetes?"
RAG Type: basic
Domain: healthcare
Expected: Fast, accurate medical information
```

**Agentic RAG:**
```
Query: "Analyze market trends"
RAG Type: agentic
Domain: finance
Expected: Multi-step analysis with tools
```

**Adaptive RAG:**
```
Query: "Classify this query type"
RAG Type: adaptive
Domain: general
Expected: Intelligent query routing
```

## Step 9: Production Deployment

### 9.1 Environment Configuration

```env
DEBUG=false
LLM_TEMPERATURE=0.5  # Lower for consistency
RATE_LIMIT_ENABLED=true
REQUESTS_PER_MINUTE=100
```

### 9.2 Using Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.main:app
```

### 9.3 Using PM2

```bash
npm install -g pm2

pm2 start backend/main.py --name "rag-api" --interpreter python3
pm2 start "python -m http.server 3000 --directory frontend" --name "rag-frontend"
```

### 9.4 Docker Production

```bash
docker build -t rag-system:latest .
docker run -d -p 8000:8000 --env-file .env rag-system:latest
```

## Step 10: Monitoring & Maintenance

### 10.1 Enable Logging

```python
# In config.py
import logging
logging.basicConfig(level=logging.INFO)
```

### 10.2 Monitor Performance

```bash
# Check vector DB size
curl http://localhost:8000/api/status

# Monitor response times
tail -f logs/access.log | grep "query"
```

### 10.3 Backup Vector DB

```bash
# Chroma
cp -r ~/.cache/chroma/ backups/chroma_backup_$(date +%Y%m%d)

# Pinecone (automatic)
# Weaviate (export)
```

## Troubleshooting

### Issue: OpenAI API Key Error

```
Error: "Authentication failed"
```

**Solution:**
- Verify API key in `.env`
- Check key has necessary permissions
- Use `OPENAI_API_KEY` environment variable

### Issue: Vector DB Connection Failed

```
Error: "Failed to connect to Chroma"
```

**Solution:**
```bash
# Verify Chroma is running
python -c "import chromadb; print('Chroma OK')"

# Restart Chroma
docker restart chroma

# Use mock DB for testing
VECTOR_DB_TYPE=mock
```

### Issue: Slow Responses

**Solutions:**
- Reduce `top_k` in configuration
- Use faster embedding model
- Increase vector DB replicas
- Enable caching
- Optimize chunk size

### Issue: High Memory Usage

**Solutions:**
- Reduce document chunk size
- Decrease `top_k`
- Use external vector DB (not in-memory)
- Enable pagination

## Performance Tuning

### Optimization Tips

```python
# Reduce latency
RETRIEVAL_TOP_K = 3  # Instead of 5
CHUNK_SIZE = 500     # Instead of 1000
LLM_TEMPERATURE = 0.3  # For consistent responses

# Reduce costs
LLM_MODEL = "gpt-3.5-turbo"  # Instead of gpt-4
EMBEDDING_DIMENSION = 512    # Instead of 1536

# Improve accuracy
RETRIEVAL_TOP_K = 10  # Get more context
CHUNK_OVERLAP = 300   # Better continuity
LLM_TEMPERATURE = 0.7  # More diverse responses
```

## Next Steps

1. **Load Custom Data**: Add your own documents
2. **Fine-tune Models**: Optimize for your domain
3. **Set up Monitoring**: Add Prometheus, Grafana
4. **Implement Caching**: Redis for speed
5. **Add Authentication**: Secure your API
6. **Deploy**: Choose your hosting platform

## Support & Resources

- 📖 [Full Documentation](./docs/)
- 💬 [FAQ](./docs/FAQ.md)
- 🐛 [Report Issues](https://github.com/rag-system/issues)
- 💡 [Contributing Guide](./CONTRIBUTING.md)
- 📧 [Contact Support](mailto:support@rag-system.com)

---

**Congratulations!** Your RAG System is now running. Start with Basic RAG and explore other types as needed.
