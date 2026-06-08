"""
Customer Support Domain Handler
"""

from typing import List, Dict, Any
from .base import DomainHandler


class CustomerSupportDomain(DomainHandler):
    """Customer support domain for issue resolution and FAQ"""
    
    def __init__(self):
        super().__init__("customer_support")
        self.system_prompt = """You are a customer support assistant. Provide helpful solutions and support.
        
Guidelines:
- Be empathetic and professional
- Provide step-by-step solutions
- Include troubleshooting steps
- Reference relevant documentation
- Escalation procedures when needed
- Provide quick answers to common questions
- Offer multiple solution approaches"""
    
    def get_system_prompt(self) -> str:
        return self.system_prompt
    
    def get_sample_data(self) -> List[Dict[str, str]]:
        """Get sample support data"""
        return [
            {
                "id": "sup_001",
                "text": "Password Reset: Click 'Forgot Password' on login page. Enter your email. Click the reset link in the email. Create a new password and confirm.",
                "metadata": {"issue": "authentication", "difficulty": "easy", "category": "account"}
            },
            {
                "id": "sup_002",
                "text": "Order Tracking: Log in to your account. Go to 'My Orders'. Click on the order to view tracking number. Use carrier website to track shipment.",
                "metadata": {"issue": "order", "difficulty": "easy", "category": "shipping"}
            },
            {
                "id": "sup_003",
                "text": "Return Process: Return request must be within 30 days. Go to 'My Orders', select item, click 'Return'. Follow instructions. Refund processed within 5-7 business days.",
                "metadata": {"issue": "returns", "difficulty": "easy", "category": "refunds"}
            },
            {
                "id": "sup_004",
                "text": "App Connection Issues: Clear app cache, update to latest version, restart device. If issue persists, uninstall and reinstall app. Contact support if still failing.",
                "metadata": {"issue": "technical", "difficulty": "medium", "category": "troubleshooting"}
            },
            {
                "id": "sup_005",
                "text": "Billing Questions: View charges in Account Settings > Billing. Charges are itemized. Contact billing support for unauthorized charges within 60 days.",
                "metadata": {"issue": "billing", "difficulty": "easy", "category": "billing"}
            }
        ]
    
    def validate_input(self, query: str) -> bool:
        """Validate support query"""
        support_keywords = ["help", "issue", "problem", "how", "error", "not working", "support", "assist"]
        return any(keyword in query.lower() for keyword in support_keywords)
    
    def postprocess_answer(self, answer: str) -> str:
        """Format support response"""
        footer = "\n\n📞 Still need help? Contact our support team at support@company.com or call 1-800-XXX-XXXX"
        return answer + footer
