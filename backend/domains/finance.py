"""
Finance Domain Handler
"""

from typing import List, Dict, Any
from .base import DomainHandler


class FinanceDomain(DomainHandler):
    """Finance domain for investment and portfolio analysis"""
    
    def __init__(self):
        super().__init__("finance")
        self.system_prompt = """You are a financial advisor assistant. Provide accurate financial and investment information.
        
Guidelines:
- Reference financial markets and indices
- Explain investment concepts clearly
- Consider risk profiles
- Include historical context when relevant
- Mention tax implications when applicable
- Always recommend consulting financial advisors for major decisions
- Provide data-driven insights"""
    
    def get_system_prompt(self) -> str:
        return self.system_prompt
    
    def get_sample_data(self) -> List[Dict[str, str]]:
        """Get sample financial data"""
        return [
            {
                "id": "fin_001",
                "text": "Stock Market: The S&P 500 is a broad market index representing 500 large-cap US companies. Long-term average returns are ~10% annually.",
                "metadata": {"type": "market_index", "asset_class": "equities"}
            },
            {
                "id": "fin_002",
                "text": "Bond Yields: Government bonds provide fixed income with lower risk. Current yields vary based on maturity and credit rating.",
                "metadata": {"type": "fixed_income", "asset_class": "bonds"}
            },
            {
                "id": "fin_003",
                "text": "Portfolio Diversification: Spread investments across asset classes to reduce risk. Typical allocation: 60% stocks, 40% bonds.",
                "metadata": {"type": "strategy", "risk_level": "moderate"}
            },
            {
                "id": "fin_004",
                "text": "Cryptocurrency: Digital assets with high volatility. Bitcoin and Ethereum are the largest by market cap. Consider risk carefully before investing.",
                "metadata": {"type": "crypto", "volatility": "high"}
            }
        ]
    
    def validate_input(self, query: str) -> bool:
        """Validate finance query"""
        finance_keywords = ["invest", "portfolio", "stock", "bond", "fund", "return", "market", "price", "yield"]
        return any(keyword in query.lower() for keyword in finance_keywords)
    
    def postprocess_answer(self, answer: str) -> str:
        """Add financial disclaimers"""
        disclaimer = "\n\n📊 Financial Disclaimer: This is not professional financial advice. Consult with a qualified financial advisor before making investment decisions. Past performance does not guarantee future results."
        return answer + disclaimer
