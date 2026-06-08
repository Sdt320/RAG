"""
Domain handlers initialization
"""

from .base import DomainHandler
from .healthcare import HealthcareDomain
from .finance import FinanceDomain
from .legal import LegalDomain
from .ecommerce import EcommerceDomain
from .customer_support import CustomerSupportDomain


class DomainFactory:
    """Factory for creating domain handlers"""
    
    _domains = {
        "healthcare": HealthcareDomain,
        "finance": FinanceDomain,
        "legal": LegalDomain,
        "ecommerce": EcommerceDomain,
        "customer_support": CustomerSupportDomain,
    }
    
    @classmethod
    def create(cls, domain: str) -> DomainHandler:
        """Create domain handler"""
        domain_class = cls._domains.get(domain.lower())
        if not domain_class:
            # Default to customer support
            domain_class = CustomerSupportDomain
        
        return domain_class()
    
    @classmethod
    def get_available_domains(cls):
        """Get available domains"""
        return list(cls._domains.keys())


__all__ = [
    "DomainHandler",
    "HealthcareDomain",
    "FinanceDomain",
    "LegalDomain",
    "EcommerceDomain",
    "CustomerSupportDomain",
    "DomainFactory",
]
