from abc import ABC, abstractmethod
from typing import Any

class BaseGraphBuilder(ABC):
    @abstractmethod
    def build(self, document_id: str, extraction: Any) -> dict:
        pass
