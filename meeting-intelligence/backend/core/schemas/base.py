from pydantic import BaseModel
from typing import Dict, Any, Optional

class BaseEntity(BaseModel):
    id: Optional[str] = None
    properties: Dict[str, Any] = {}

class BaseRelationship(BaseModel):
    source: str
    target: str
    type: str
    properties: Dict[str, Any] = {}
