"""
Legal Domain Handler
"""

from typing import List, Dict, Any
from .base import DomainHandler


class LegalDomain(DomainHandler):
    """Legal domain for contract and compliance analysis"""
    
    def __init__(self):
        super().__init__("legal")
        self.system_prompt = """You are a legal information assistant. Provide accurate legal and compliance information.
        
Guidelines:
- Reference relevant laws and regulations
- Explain legal concepts in clear language
- Consider jurisdiction-specific rules
- Include important compliance requirements
- Mention potential legal implications
- Always recommend consulting attorneys for legal matters
- Provide regulatory frameworks"""
    
    def get_system_prompt(self) -> str:
        return self.system_prompt
    
    def get_sample_data(self) -> List[Dict[str, str]]:
        """Get sample legal data"""
        return [
            {
                "id": "leg_001",
                "text": "GDPR Compliance: Organizations must implement data protection measures, obtain user consent, and handle data breaches within 72 hours.",
                "metadata": {"type": "regulation", "jurisdiction": "EU", "domain": "data_privacy"}
            },
            {
                "id": "leg_002",
                "text": "Contract Terms: Key clauses include payment terms, liability limitations, intellectual property rights, and dispute resolution mechanisms.",
                "metadata": {"type": "contract_clause", "domain": "commercial_law"}
            },
            {
                "id": "leg_003",
                "text": "Employment Law: Employers must comply with minimum wage laws, working hour regulations, and anti-discrimination policies.",
                "metadata": {"type": "regulation", "domain": "employment_law"}
            },
            {
                "id": "leg_004",
                "text": "Intellectual Property: Protects creations through patents, trademarks, and copyrights. Registration requirements vary by country.",
                "metadata": {"type": "ip_law", "protection_type": "multiple"}
            }
        ]
    
    def validate_input(self, query: str) -> bool:
        """Validate legal query"""
        legal_keywords = ["contract", "law", "compliance", "regulation", "legal", "clause", "agreement"]
        return any(keyword in query.lower() for keyword in legal_keywords)
    
    def postprocess_answer(self, answer: str) -> str:
        """Add legal disclaimers"""
        disclaimer = "\n\n⚖️ Legal Disclaimer: This information is for educational purposes only and does not constitute legal advice. Consult with a qualified attorney for legal matters."
        return answer + disclaimer
