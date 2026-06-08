"""
Healthcare Domain Handler
"""

from typing import List, Dict, Any
from .base import DomainHandler


class HealthcareDomain(DomainHandler):
    """Healthcare domain for medical QA"""
    
    def __init__(self):
        super().__init__("healthcare")
        self.system_prompt = """You are a medical information assistant. Provide accurate, evidence-based medical information.
        
Guidelines:
- Base answers on medical literature and guidelines
- Include relevant medical terminology
- Provide citations when possible
- Always recommend consulting healthcare professionals for diagnosis
- Mention important safety information
- Structure answers clearly with key points"""
    
    def get_system_prompt(self) -> str:
        return self.system_prompt
    
    def get_sample_data(self) -> List[Dict[str, str]]:
        """Get sample medical data"""
        return [
            {
                "id": "med_001",
                "text": "Type 2 Diabetes: A chronic disease affecting how the body processes blood glucose. Risk factors include obesity, sedentary lifestyle, and age.",
                "metadata": {"type": "disease", "domain": "endocrinology"}
            },
            {
                "id": "med_002",
                "text": "Hypertension management: Treatment includes lifestyle modifications, diet changes, and medication. Regular monitoring is essential.",
                "metadata": {"type": "treatment", "domain": "cardiology"}
            },
            {
                "id": "med_003",
                "text": "COVID-19 Vaccines: Effective at preventing severe disease and hospitalization. Multiple types available with high safety profiles.",
                "metadata": {"type": "vaccination", "domain": "infectious_disease"}
            }
        ]
    
    def validate_input(self, query: str) -> bool:
        """Validate medical query"""
        medical_keywords = ["symptom", "disease", "treatment", "medication", "vaccine", "condition"]
        return any(keyword in query.lower() for keyword in medical_keywords)
    
    def postprocess_answer(self, answer: str) -> str:
        """Add medical disclaimers"""
        disclaimer = "\n\n⚠️ Medical Disclaimer: This information is for educational purposes. Always consult healthcare professionals for medical advice, diagnosis, or treatment."
        return answer + disclaimer
