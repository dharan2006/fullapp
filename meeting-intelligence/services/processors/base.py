"""
Base Processor - Abstract class that all scenario processors inherit from
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
import time
import re

from core.models import (
    UniversalDocument, 
    AnalysisResult, 
    Graph, 
    GraphNode, 
    GraphEdge
)
from core.types import ScenarioType, NodeType, EdgeType
from utils.logger import setup_logger

logger = setup_logger(__name__)

class BaseProcessor(ABC):
    """
    Abstract base class for all document processors
    """
    
    def __init__(self, llm_service=None):
        self.llm_service = llm_service
        self.scenario = self.get_scenario()
        logger.info(f"🔧 Initialized {self.__class__.__name__} for scenario: {self.scenario.value}")
    
    @abstractmethod
    def get_scenario(self) -> ScenarioType:
        """Return the scenario this processor handles"""
        pass
    
    @abstractmethod
    def extract_structured_data(self, document: UniversalDocument) -> Dict[str, Any]:
        """Extract scenario-specific structured data from document"""
        pass
    
    @abstractmethod
    def build_graph(self, structured_data: Dict[str, Any]) -> Graph:
        """Build knowledge graph from structured data"""
        pass
    
    @abstractmethod
    def generate_summary(self, structured_data: Dict[str, Any]) -> str:
        """Generate human-readable summary"""
        pass
    
    def analyze(self, document: UniversalDocument) -> AnalysisResult:
        """
        Main analysis pipeline - orchestrates the entire process
        """
        logger.info(f"📊 Starting analysis for document: {document.id}")
        start_time = time.time()
        
        try:
            # Step 1: Extract
            logger.info("  → Step 1: Extracting structured data...")
            structured_data = self.extract_structured_data(document)
            
            # Step 2: Build Graph
            logger.info("  → Step 2: Building knowledge graph...")
            graph = self.build_graph(structured_data)
            
            # Step 3: Summary
            logger.info("  → Step 3: Generating summary...")
            summary = self.generate_summary(structured_data)
            
            # Step 4: Result
            processing_time = time.time() - start_time
            logger.info(f"✅ Analysis complete in {processing_time:.2f}s")
            
            return AnalysisResult(
                document_id=document.id,
                scenario=self.scenario,
                summary=summary,
                structured_data=structured_data,
                graph=graph,
                metadata={
                    "processor": self.__class__.__name__,
                    "node_count": len(graph.nodes),
                    "edge_count": len(graph.edges)
                },
                processing_time=processing_time,
                model_used=self.llm_service.model if self.llm_service else "unknown"
            )
            
        except Exception as e:
            logger.error(f"❌ Analysis failed: {e}", exc_info=True)
            raise

    # Helpers
    def create_node(self, node_id: str, label: str, node_type: NodeType, **properties) -> GraphNode:
        return GraphNode(id=node_id, label=label, type=node_type, properties=properties)
    
    def create_edge(self, source_id: str, target_id: str, relation: EdgeType, **properties) -> GraphEdge:
        return GraphEdge(source=source_id, target=target_id, relation=relation, properties=properties)

def sanitize_node_id(text: str) -> str:
    node_id = re.sub(r'[^a-zA-Z0-9\s]', '', text.lower())
    node_id = re.sub(r'\s+', '_', node_id.strip())
    return node_id[:50]
