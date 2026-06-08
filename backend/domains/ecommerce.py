"""
E-commerce Domain Handler
"""

from typing import List, Dict, Any
from .base import DomainHandler


class EcommerceDomain(DomainHandler):
    """E-commerce domain for product search and recommendations"""
    
    def __init__(self):
        super().__init__("ecommerce")
        self.system_prompt = """You are an e-commerce assistant. Provide helpful product information and recommendations.
        
Guidelines:
- Include product specifications and features
- Provide pricing context
- Consider customer needs and use cases
- Include availability information
- Mention customer reviews when relevant
- Highlight special offers or discounts
- Provide comparative analysis when helpful"""
    
    def get_system_prompt(self) -> str:
        return self.system_prompt
    
    def get_sample_data(self) -> List[Dict[str, str]]:
        """Get sample product data"""
        return [
            {
                "id": "prod_001",
                "text": "Wireless Headphones: Premium sound quality, 30-hour battery life, active noise cancellation, bluetooth 5.0. Price: $299. Rating: 4.8/5 stars.",
                "metadata": {"category": "electronics", "price_range": "200-400", "rating": 4.8}
            },
            {
                "id": "prod_002",
                "text": "Running Shoes: Lightweight design, breathable mesh, cushioned sole. Suitable for marathons. Price: $120. Rating: 4.6/5 stars.",
                "metadata": {"category": "footwear", "price_range": "100-150", "rating": 4.6}
            },
            {
                "id": "prod_003",
                "text": "Coffee Maker: Programmable, 12-cup capacity, keeps coffee warm for 2 hours. Stainless steel. Price: $45. Rating: 4.5/5 stars.",
                "metadata": {"category": "kitchen", "price_range": "30-60", "rating": 4.5}
            },
            {
                "id": "prod_004",
                "text": "Laptop Stand: Adjustable height, aluminum construction, supports up to 20kg. Improves ergonomics. Price: $35. Rating: 4.7/5 stars.",
                "metadata": {"category": "office", "price_range": "20-50", "rating": 4.7}
            }
        ]
    
    def validate_input(self, query: str) -> bool:
        """Validate ecommerce query"""
        ecommerce_keywords = ["product", "buy", "price", "recommend", "find", "product", "order", "shop"]
        return any(keyword in query.lower() for keyword in ecommerce_keywords)
    
    def postprocess_answer(self, answer: str) -> str:
        """Format ecommerce response"""
        note = "\n\n💳 Note: Prices and availability are subject to change. Visit our store for current information and to place orders."
        return answer + note
