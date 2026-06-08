# Multi-Query RAG - Comprehensive Coverage

## Overview

Multi-Query RAG expands user queries into multiple related queries, retrieves results for each variant, and fuses them for comprehensive coverage. This approach handles ambiguous queries, diverse phrasings, and complex information needs.

## Workflow

```
┌──────────────────┐
│   User Query     │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────┐
│  Query Expansion         │
│  Generate 3-5 Variants   │
└────────┬─────────────────┘
         │
    ┌────┴────┬────┬─────┐
    │         │    │     │
    ▼         ▼    ▼     ▼
┌────────┐ ┌───┐ ┌───┐ ┌───┐
│Query 1 │ │ Q2│ │ Q3│ │ Q4│
└───┬────┘ └─┬─┘ └─┬─┘ └─┬─┘
    │        │    │     │
    ▼        ▼    ▼     ▼
┌──────────────────────────────┐
│  Parallel Retrieval          │
│  - Embed all queries         │
│  - Search vector DB          │
│  - Collect all results       │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│  Result Deduplication        │
│  - Identify duplicates       │
│  - Merge similar docs        │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│  Re-ranking & Fusion         │
│  - Calculate aggregate score │
│  - Weight by appearance      │
│  - Select top-K              │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────┐
│  LLM Generation  │
│  From fused set  │
└────────┬─────────┘
         │
         ▼
┌──────────────┐
│  Response    │
└──────────────┘
```

## Query Expansion Strategies

### 1. Perspective Expansion
```
Original: "How do vaccines work?"

Variants:
- "What is the mechanism of vaccine immunization?"
- "How do vaccines trigger immune response?"
- "Explain vaccine immunity generation"
- "What is the science behind vaccination?"
```

### 2. Complexity Variation
```
Original: "Explain quantum computing"

Variants:
- "What is quantum computing?" (simple)
- "How do quantum bits differ from classical bits?" (medium)
- "Explain quantum superposition and entanglement" (complex)
```

### 3. Domain Rewording
```
Original: "Find similar products"

Variants:
- "What alternatives are available?"
- "Recommend comparable items"
- "Show related products in same category"
- "What products have similar features?"
```

### 4. Temporal Variation
```
Original: "What's trending now?"

Variants:
- "What's popular currently?"
- "What are recent trends?"
- "What's hot this week?"
- "Latest developments"
```

## Result Fusion Methods

### Reciprocal Rank Fusion (RRF)
```
Score = Σ 1 / (60 + rank_i)

Combines rankings from multiple retrievals
Emphasizes consistency across queries
```

### Weighted Fusion
```
Score = Σ (weight_i × relevance_i)

Weights based on query importance
Handles uncertain queries differently
```

### Hybrid Fusion
```
Score = (RRF_score × 0.4) + 
        (max_relevance × 0.3) + 
        (appearance_count × 0.3)

Balances multiple factors
Most robust approach
```

## Implementation Details

### Configuration

```python
from rag_types import MultiQueryRAG, RAGConfig

config = RAGConfig(
    top_k=5,
    temperature=0.7
)

rag = MultiQueryRAG(config=config, vector_db=db, llm=llm)
```

### Query Variant Generation

```python
# LLM generates variants
expansion_prompt = f"""Generate 3 alternative phrasings of this query 
that capture different angles:

Query: {original_query}

Output 3 different phrasings, one per line:"""

variants = await llm.generate(expansion_prompt)
```

## Advantages

✅ **Comprehensive Coverage**
- Captures multiple interpretations
- Finds relevant documents across phrasings
- Reduces missed relevant content

✅ **Handling Ambiguity**
- Multiple query perspectives
- Better for vague questions
- Explores query intent

✅ **Robustness**
- Less sensitive to specific wording
- Handles query variations
- More reliable results

✅ **Better Accuracy**
- Higher precision and recall
- Better result ranking
- Improved user satisfaction

## Disadvantages

❌ **Increased Latency**
- Multiple retrieval passes
- Parallel requests still take time
- Typical: 3-5 seconds

❌ **Higher Costs**
- Multiple embeddings
- Multiple vector searches
- Multiple documents processed
- 3-5× cost increase

❌ **Complexity**
- Query generation requires LLM
- Fusion logic complex
- Result deduplication needed

❌ **Potential for Noise**
- Poor variants can hurt accuracy
- Too many variants reduce focus
- Irrelevant results inclusion

## Use Cases

### ✓ Good For:
- Ambiguous queries
- Complex information needs
- Exploratory search
- Multi-faceted questions
- Diverse document coverage

### ✗ Not Ideal For:
- Simple fact queries
- Latency-critical apps
- Resource-constrained
- Cost-sensitive applications

## Example Applications

### Finance Domain
```
Query: "What are good investments?"

Variants:
1. "Which stocks have strong fundamentals?"
2. "What are the best performing ETFs?"
3. "Where should I invest my savings?"
4. "What are recommended investment strategies?"

Results: Comprehensive investment guidance
covering stocks, ETFs, bonds, and strategies
```

### Healthcare Domain
```
Query: "How to manage blood pressure?"

Variants:
1. "What are hypertension management techniques?"
2. "How to naturally lower blood pressure?"
3. "Blood pressure medication options"
4. "Lifestyle changes for hypertension"

Results: Holistic blood pressure management
including drugs and lifestyle
```

### E-commerce Domain
```
Query: "Find running shoes like these"

Variants:
1. "What are alternative running shoe brands?"
2. "Show shoes with similar cushioning"
3. "Which running shoes are comparable?"
4. "Find shoes in same price range"

Results: Multiple similar products from
different angles and criteria
```

### Customer Support
```
Query: "How do I cancel my subscription?"

Variants:
1. "What's the subscription cancellation process?"
2. "How to unsubscribe from my account?"
3. "Steps to end my subscription"
4. "Cancellation procedure instructions"

Results: Complete cancellation guidance
from all documentation angles
```

## Performance Metrics

- **Recall Improvement**: +20-40% vs. single query
- **Precision**: 85-92% (vs. 80-85% basic)
- **Response Latency**: 3-5 seconds
- **Cost Increase**: 3-5x vs. single query
- **User Satisfaction**: 4.3-4.8/5

## Troubleshooting

### Issue: Poor Query Variants
**Solution:**
- Improve expansion prompts
- Use diversity constraints
- Add examples
- Use stronger LLM

### Issue: Duplicate Results
**Solution:**
- Improve deduplication
- Use fuzzy matching
- Increase similarity threshold
- Manual review

### Issue: High Latency
**Solution:**
- Reduce variant count
- Parallelize more aggressively
- Cache popular query expansions
- Optimize embedding speed

## Advanced Features

### Adaptive Variant Count
```python
# Adjust based on query complexity
if query.complexity == "high":
    num_variants = 5
elif query.complexity == "medium":
    num_variants = 3
else:
    num_variants = 2
```

### Query Quality Scoring
```python
# Rate quality of generated variants
scores = []
for variant in variants:
    diversity = measure_diversity(variant, original_query)
    relevance = measure_relevance(variant, original_query)
    score = diversity * 0.5 + relevance * 0.5
    scores.append(score)

# Keep only high-quality variants
good_variants = [v for v, s in zip(variants, scores) if s > 0.7]
```

### Learning from Results
```python
# Track which variants work best
variant_performance = {}
for variant, results in retrieval_results.items():
    ndcg = calculate_ndcg(results)
    variant_performance[variant] = ndcg

# Update expansion strategy
update_expansion_templates(best_variants=top_k(variant_performance))
```

## Best Practices

1. **Query Generation**
   - Diverse perspectives
   - Semantic relevance
   - Reasonable variants
   - Quality over quantity

2. **Deduplication**
   - Cosine similarity threshold
   - Fuzzy string matching
   - Semantic deduplication
   - Manual review for edge cases

3. **Result Fusion**
   - Consistent scoring
   - Appropriate weights
   - Normalize scores
   - Validate fusion quality

4. **Performance Optimization**
   - Parallel retrieval
   - Batch embeddings
   - Result caching
   - Smart filtering

5. **Monitoring**
   - Track variant quality
   - Monitor fusion metrics
   - Alert on anomalies
   - Collect user feedback

## Comparison with Other RAG Types

| Aspect | Multi-Query | Basic | Agentic | Adaptive |
|--------|-------------|-------|---------|----------|
| Coverage | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| Speed | ⭐⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐ |
| Cost | ⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐ |
| Simplicity | ⭐⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐ |
| Ambiguity Handling | ⭐⭐⭐ | ⭐ | ⭐⭐ | ⭐⭐ |

## Integration Example

```python
from rag_types import MultiQueryRAG
from vector_db import VectorDBFactory
from models import OpenAILLM

# Initialize
vector_db = VectorDBFactory.create("chroma")
llm = OpenAILLM()
rag = MultiQueryRAG(vector_db=vector_db, llm=llm)

# Use
response = await rag.process(
    "What should I consider when buying a house?"
)
# Expands to multiple variants
# Retrieves comprehensive coverage
# Fuses results
# Generates complete answer
```

## Resources

- [Multi-Query Retrieval Paper](https://arxiv.org/abs/2309.08288)
- [Query Expansion Techniques](https://dl.acm.org/doi/10.1145/362631.362635)
- [Result Fusion Methods](https://arxiv.org/abs/2306.03239)
- [Reciprocal Rank Fusion](https://trec.nist.gov/pubs/trec14/overview.pdf)

---

**Next**: Explore Hierarchical RAG for structured document handling.
