from abc import ABC, abstractmethod
from typing import Any, Tuple

class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, text: str) -> Tuple[Any, dict]:
        pass
