"""
Base Domain Handler
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class DomainHandler(ABC):
    """Base class for domain-specific handlers"""
    
    def __init__(self, domain_name: str):
        self.domain_name = domain_name
        self.system_prompt = ""
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get domain-specific system prompt"""
        pass
    
    @abstractmethod
    def get_sample_data(self) -> List[Dict[str, str]]:
        """Get sample data for domain"""
        pass
    
    @abstractmethod
    def validate_input(self, query: str) -> bool:
        """Validate query for domain"""
        pass
    
    @abstractmethod
    def postprocess_answer(self, answer: str) -> str:
        """Post-process answer for domain"""
        pass
