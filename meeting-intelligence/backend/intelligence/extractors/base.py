from abc import ABC, abstractmethod
from typing import Any
from backend.intelligence.llm.client import llm_client

class BaseExtractor(ABC):
    def __init__(self):
        self.llm = llm_client
        
    @abstractmethod
    def extract(self, text: str) -> Any:
        pass
