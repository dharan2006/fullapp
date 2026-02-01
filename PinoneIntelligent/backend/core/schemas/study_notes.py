from pydantic import BaseModel, Field
from typing import List, Optional

class Concept(BaseModel):
    """Represents a concept extracted from study notes"""
    name: str = Field(default="Unknown Concept", description="Concept name")
    definition: str = Field(default="", description="Clear definition")
    category: str = Field(default="General", description="Subject/topic")
    importance: str = Field(default="medium", description="high/medium/low")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0, description="LLM confidence 0-1")
    source_span: str = Field(default="", description="Text excerpt where found")

class Relationship(BaseModel):
    """Relationship between concepts"""
    source: str = Field(default="Unknown Source", description="Source concept name")
    target: str = Field(default="Unknown Target", description="Target concept name")
    type: str = Field(default="related_to", description="contains/depends_on/contrasts_with")
    description: str = Field(default="", description="How they relate")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)

class Definition(BaseModel):
    """Technical definition"""
    term: str = Field(default="Unknown Term")
    meaning: str = Field(default="Unknown Meaning")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)

class Formula(BaseModel):
    """Mathematical formula or rule"""
    name: str = Field(default="Unknown Formula")
    formula: str = Field(default="")
    usage: str = Field(default="")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)

class StudyNotesExtraction(BaseModel):
    """Complete extraction result for study notes"""
    concepts: List[Concept] = Field(default_factory=list)
    definitions: List[Definition] = Field(default_factory=list)
    formulas: List[Formula] = Field(default_factory=list)
    relationships: List[Relationship] = Field(default_factory=list)
    
    # Extraction metadata
    extraction_status: dict = Field(default_factory=dict)  # Per-field status
    overall_confidence: float = Field(default=0.0)
