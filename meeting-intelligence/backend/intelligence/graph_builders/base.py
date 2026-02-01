from abc import ABC, abstractmethod
from typing import Any, List
from backend.database.neo4j_client import neo4j_client

class BaseGraphBuilder(ABC):
    def __init__(self):
        self.db = neo4j_client
        
    @abstractmethod
    def build(self, extraction_result: Any, document_id: str):
        pass
