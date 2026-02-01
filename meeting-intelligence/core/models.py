"""
Core Data Models for Pi One Intelligence Platform
All processors work with these standardized models
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from core.types import SourceType, ScenarioType, NodeType, EdgeType

# ============================================
# GRAPH MODELS
# ============================================

@dataclass
class GraphNode:
    """Universal knowledge graph node"""
    id: str
    label: str
    type: NodeType
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "type": self.type.value,
            "properties": self.properties
        }

@dataclass
class GraphEdge:
    """Universal knowledge graph edge/relationship"""
    source: str  # Node ID
    target: str  # Node ID
    relation: EdgeType
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "relation": self.relation.value,
            "properties": self.properties
        }

@dataclass
class Graph:
    """Complete knowledge graph"""
    nodes: List[GraphNode] = field(default_factory=list)
    edges: List[GraphEdge] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_node(self, node: GraphNode) -> None:
        if not any(n.id == node.id for n in self.nodes):
            self.nodes.append(node)
    
    def add_edge(self, edge: GraphEdge) -> None:
        if not any(e.source == edge.source and e.target == edge.target and e.relation == edge.relation for e in self.edges):
            self.edges.append(edge)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
            "metadata": self.metadata
        }

# ============================================
# DOCUMENT MODELS
# ============================================

@dataclass
class DocumentMetadata:
    """Universal document metadata"""
    title: Optional[str] = None
    author: Optional[str] = None
    date: Optional[str] = None
    participants: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    source_file: Optional[str] = None
    word_count: int = 0
    extra: Dict[str, Any] = field(default_factory=dict)

@dataclass
class UniversalDocument:
    """
    Universal document model - all parsers produce this
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_type: SourceType = SourceType.UPLOAD
    scenario: Optional[ScenarioType] = None
    raw_text: str = ""
    metadata: DocumentMetadata = field(default_factory=DocumentMetadata)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def get_text_preview(self, max_chars: int = 500) -> str:
        return self.raw_text[:max_chars] + ("..." if len(self.raw_text) > max_chars else "")

@dataclass
class AnalysisResult:
    """
    Universal analysis output - all processors produce this
    """
    document_id: str
    scenario: ScenarioType
    summary: str
    structured_data: Dict[str, Any]
    graph: Graph
    metadata: Dict[str, Any] = field(default_factory=dict)
    processing_time: float = 0.0
    model_used: str = "llama3:latest"
    created_at: datetime = field(default_factory=datetime.utcnow)
