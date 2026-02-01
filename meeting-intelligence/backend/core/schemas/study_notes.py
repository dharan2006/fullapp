from pydantic import BaseModel
from typing import List, Optional

class Concept(BaseModel):
    name: str
    definition: str
    category: Optional[str] = "General"
    importance: Optional[str] = "medium"

class Relationship(BaseModel):
    source: str
    target: str
    type: str
    description: Optional[str] = None

class StudyNotesExtraction(BaseModel):
    concepts: List[Concept]
    relationships: List[Relationship]
