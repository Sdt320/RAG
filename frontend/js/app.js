// API Configuration
const API_BASE = 'http://localhost:8000/api';

// RAG Type Descriptions
const RAG_DESCRIPTIONS = {
    basic: {
        name: 'Basic RAG',
        description: 'Simple and fast retrieval + generation',
        workflow: 'Query → Embed → Search → Generate',
        advantages: ['Fast responses', 'Simple implementation', 'Effective for QA'],
        disadvantages: ['Limited reasoning', 'No tool use']
    },
    agentic: {
        name: 'Agentic RAG',
        description: 'Agent with tools and multi-step reasoning',
        workflow: 'Query → Analyze → Use Tools → Reason → Generate',
        advantages: ['Multi-step reasoning', 'Tool integration', 'Complex tasks'],
        disadvantages: ['Slower execution', 'Higher costs']
    },
    adaptive: {
        name: 'Adaptive RAG',
        description: 'Query analysis and intelligent routing',
        workflow: 'Query → Classify → Choose Strategy → Retrieve → Generate',
        advantages: ['Intelligent routing', 'Domain aware', 'Optimal per query'],
        disadvantages: ['More complex', 'Configuration needed']
    },
    multiquery: {
        name: 'Multi-Query RAG',
        description: 'Query expansion and result fusion',
        workflow: 'Query → Expand → Multi-Search → Fuse → Generate',
        advantages: ['Better coverage', 'Diverse queries', 'Result fusion'],
        disadvantages: ['Higher latency', 'More API calls']
    },
    hierarchical: {
        name: 'Hierarchical RAG',
        description: 'Document hierarchy aware retrieval',
        workflow: 'Query → Search Hierarchy → Retrieve Details → Generate',
        advantages: ['Long documents', 'Better context', 'Efficient'],
        disadvantages: ['Complex indexing', 'More memory']
    }
};

// Initialize on document load
document.addEventListener('DOMContentLoaded', async () => {
    await checkHealth();
    setupEventListeners();
    await loadRAGInfo('basic');
});

// Setup event listeners
function setupEventListeners() {
    document.getElementById('submitBtn').addEventListener('click', submitQuery);
    document.getElementById('updateConfigBtn').addEventListener('click', updateConfig);
    document.getElementById('queryInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && e.ctrlKey) {
            submitQuery();
        }
    });
    document.getElementById('ragType').addEventListener('change', (e) => {
        loadRAGInfo(e.target.value);
    });
}

// Check API health
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE.replace('/api', '')}/health`);
        const data = await response.json();
        
        updateHealthIndicator(true);
        document.getElementById('apiStatus').textContent = data.status;
    } catch (error) {
        updateHealthIndicator(false);
        document.getElementById('apiStatus').textContent = 'Offline';
    }
}

// Update health indicator
function updateHealthIndicator(healthy) {
    const indicator = document.getElementById('healthIndicator');
    const dot = indicator.querySelector('.status-dot');
    const text = indicator.querySelector('.status-text');
    
    if (healthy) {
        dot.style.background = '#4ade80';
        text.textContent = 'Connected';
    } else {
        dot.style.background = '#ef4444';
        text.textContent = 'Disconnected';
    }
}

// Load RAG info
async function loadRAGInfo(ragType) {
    const info = RAG_DESCRIPTIONS[ragType];
    const content = document.getElementById('ragInfoContent');
    
    if (info) {
        content.innerHTML = `
            <div>
                <strong>${info.name}</strong>
                <p>${info.description}</p>
                
                <strong style="display: block; margin-top: 1rem;">Workflow:</strong>
                <p>${info.workflow}</p>
                
                <strong style="display: block; margin-top: 1rem;">✅ Advantages:</strong>
                <ul style="margin-left: 1.5rem; margin-top: 0.5rem;">
                    ${info.advantages.map(a => `<li>${a}</li>`).join('')}
                </ul>
                
                <strong style="display: block; margin-top: 1rem;">❌ Disadvantages:</strong>
                <ul style="margin-left: 1.5rem; margin-top: 0.5rem;">
                    ${info.disadvantages.map(d => `<li>${d}</li>`).join('')}
                </ul>
            </div>
        `;
    }
}

// Submit query
async function submitQuery() {
    const query = document.getElementById('queryInput').value.trim();
    
    if (!query) {
        showError('Please enter a query');
        return;
    }
    
    const ragType = document.getElementById('ragType').value;
    const domain = document.getElementById('domain').value;
    const topK = parseInt(document.getElementById('topK').value);
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE}/query`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                query: query,
                rag_type: ragType,
                domain: domain,
                top_k: topK
            })
        });
        
        if (!response.ok) {
            throw new Error(`API error: ${response.statusText}`);
        }
        
        const data = await response.json();
        displayResults(data);
    } catch (error) {
        showError(error.message);
    } finally {
        showLoading(false);
    }
}

// Display results
function displayResults(data) {
    if (!data.success) {
        showError(data.error || 'Failed to process query');
        return;
    }
    
    const resultsSection = document.getElementById('resultsSection');
    const answerContent = document.getElementById('answerContent');
    const sourcesContent = document.getElementById('sourcesContent');
    const metadataContent = document.getElementById('metadataContent');
    
    // Display answer
    answerContent.innerHTML = `<p>${data.answer || 'No answer generated'}</p>`;
    
    // Display sources
    if (data.sources && data.sources.length > 0) {
        sourcesContent.innerHTML = data.sources.map((source, idx) => `
            <div class="source-item">
                <strong>[${idx + 1}] Source ${idx + 1}</strong>
                <p>${source.text.substring(0, 200)}${source.text.length > 200 ? '...' : ''}</p>
                ${source.score ? `<div class="source-score">Relevance Score: ${(source.score * 100).toFixed(1)}%</div>` : ''}
            </div>
        `).join('');
    } else {
        sourcesContent.innerHTML = '<p>No sources retrieved</p>';
    }
    
    // Display metadata
    if (data.metadata) {
        const metaItems = Object.entries(data.metadata).map(([key, value]) => `
            <div class="metadata-item">
                <strong>${key}:</strong> ${JSON.stringify(value)}
            </div>
        `).join('');
        metadataContent.innerHTML = metaItems || '<p>No metadata available</p>';
    }
    
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Update configuration
async function updateConfig() {
    const ragType = document.getElementById('ragType').value;
    const domain = document.getElementById('domain').value;
    const topK = parseInt(document.getElementById('topK').value);
    
    try {
        const response = await fetch(`${API_BASE}/config`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                rag_type: ragType,
                domain: domain,
                top_k: topK
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showSuccess('Configuration updated successfully');
        } else {
            showError(data.message || 'Failed to update config');
        }
    } catch (error) {
        showError(error.message);
    }
}

// Show/hide loading indicator
function showLoading(show) {
    document.getElementById('loadingIndicator').style.display = show ? 'block' : 'none';
}

// Show error message
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    const errorText = errorDiv.querySelector('.error-text');
    errorText.textContent = message;
    errorDiv.style.display = 'flex';
    
    setTimeout(() => {
        errorDiv.style.display = 'none';
    }, 5000);
}

// Show success message
function showSuccess(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.style.background = '#dcfce7';
    errorDiv.style.borderColor = '#bbf7d0';
    errorDiv.style.color = '#166534';
    
    const errorText = errorDiv.querySelector('.error-text');
    errorText.textContent = message;
    errorDiv.style.display = 'flex';
    
    setTimeout(() => {
        errorDiv.style.display = 'none';
        errorDiv.style.background = '#fee2e2';
        errorDiv.style.borderColor = '#fecaca';
        errorDiv.style.color = '#dc2626';
    }, 3000);
}

// Periodic health check
setInterval(checkHealth, 30000);
