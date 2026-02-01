# Unified Visualization Extractor
# Handles extraction for all visualization types

import json
import logging
from typing import Dict, Any, Optional, List
from intelligence.llm.client import LLMClient

# Import all prompts
from intelligence.llm.prompts.study_notes import STUDY_NOTES_EXTRACTION_PROMPT
from intelligence.llm.prompts.knowledge_graph import KNOWLEDGE_GRAPH_EXTRACTION_PROMPT
from intelligence.llm.prompts.mindmap import MINDMAP_EXTRACTION_PROMPT
from intelligence.llm.prompts.flashcards import FLASHCARDS_EXTRACTION_PROMPT
from intelligence.llm.prompts.timeline import TIMELINE_EXTRACTION_PROMPT
from intelligence.llm.prompts.action_items import ACTION_ITEMS_EXTRACTION_PROMPT
from intelligence.llm.prompts.decision_tree import DECISION_TREE_EXTRACTION_PROMPT
from intelligence.llm.prompts.gantt import GANTT_EXTRACTION_PROMPT
from intelligence.llm.prompts.hierarchy import HIERARCHY_EXTRACTION_PROMPT
from intelligence.llm.prompts.citations import CITATIONS_EXTRACTION_PROMPT
from intelligence.llm.prompts.methodology import METHODOLOGY_EXTRACTION_PROMPT

from intelligence.llm.prompts.strategy import STRATEGY_EXTRACTION_PROMPT
from intelligence.llm.prompts.swot import SWOT_EXTRACTION_PROMPT

logger = logging.getLogger(__name__)

# Visualization type to prompt mapping
VISUALIZATION_PROMPTS = {
    # Study Notes visualizations
    "knowledge_graph": KNOWLEDGE_GRAPH_EXTRACTION_PROMPT,  # NEW universal prompt
    "mindmap": MINDMAP_EXTRACTION_PROMPT,
    "flashcards": FLASHCARDS_EXTRACTION_PROMPT,
    
    # Meeting visualizations
    "timeline": TIMELINE_EXTRACTION_PROMPT,
    "action_items": ACTION_ITEMS_EXTRACTION_PROMPT,
    "decision_tree": DECISION_TREE_EXTRACTION_PROMPT,
    
    # Project Plan visualizations
    "gantt": GANTT_EXTRACTION_PROMPT,
    "dependency_graph": GANTT_EXTRACTION_PROMPT,  # Reuses Gantt for dependencies
    "hierarchy": HIERARCHY_EXTRACTION_PROMPT,
    
    # Research Paper visualizations
    "citations": CITATIONS_EXTRACTION_PROMPT,
    "methodology": METHODOLOGY_EXTRACTION_PROMPT,
    "concept_map": STUDY_NOTES_EXTRACTION_PROMPT,  # Reuses study notes
    
    # Business Document visualizations

    "strategy": STRATEGY_EXTRACTION_PROMPT,
    "swot": SWOT_EXTRACTION_PROMPT,
}

# Document type to available visualizations mapping
DOCUMENT_VISUALIZATIONS = {
    "study_notes": ["knowledge_graph", "mindmap", "flashcards"],
    "meeting": ["knowledge_graph", "timeline", "action_items", "decision_tree"],
    "project_plan": ["knowledge_graph", "gantt", "dependency_graph", "hierarchy"],
    "research_paper": ["knowledge_graph", "citations", "methodology", "concept_map"],
    "business_doc": ["knowledge_graph", "strategy", "swot"],
    "any_document": ["knowledge_graph"],
}


class VisualizationExtractor:
    """Unified extractor for all visualization types"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
        
    def get_available_visualizations(self, document_type: str) -> List[str]:
        """Get list of available visualizations for a document type"""
        return DOCUMENT_VISUALIZATIONS.get(document_type, ["knowledge_graph"])
    
    def extract(self, text: str, visualization_type: str) -> Dict[str, Any]:
        """Extract data for a specific visualization type"""
        logger.info(f"Extracting {visualization_type} visualization data...")
        
        if visualization_type not in VISUALIZATION_PROMPTS:
            logger.error(f"Unknown visualization type: {visualization_type}")
            return {"error": f"Unknown visualization type: {visualization_type}"}
        
        prompt_template = VISUALIZATION_PROMPTS[visualization_type]
        
        try:
            # Format prompt with text
            prompt = prompt_template.format(text=text[:15000])  # Limit text length
            
            # Special config for knowledge graphs
            if visualization_type == "knowledge_graph":
                llm_config = {
                    "temperature": 0.3,
                    "max_tokens": 3000,
                    "top_p": 0.9,
                }
                response = self.llm.generate(prompt, **llm_config)
            else:
                response = self.llm.generate(prompt)
            
            # Parse JSON response
            data = self._parse_json_response(response)
            
            # Post-process graph
            if visualization_type == "knowledge_graph" and data:
                data = self._validate_graph_data(data)
            
            if data is None:
                logger.warning(f"Failed to parse {visualization_type} response")
                return {
                    "type": visualization_type,
                    "status": "failed",
                    "error": "Failed to parse LLM response",
                    "raw_response": response[:500]
                }
            


            return {
                "type": visualization_type,
                "status": "success",
                "data": data
            }
            
        except Exception as e:
            logger.error(f"Error extracting {visualization_type}: {e}")
            return {
                "type": visualization_type,
                "status": "failed",
                "error": str(e)
            }
    
    def extract_multiple(self, text: str, visualization_types: List[str]) -> Dict[str, Dict]:
        """Extract data for multiple visualization types"""
        results = {}
        
        for viz_type in visualization_types:
            logger.info(f"Processing visualization: {viz_type}")
            results[viz_type] = self.extract(text, viz_type)
            
        # Compute overall status
        success_count = sum(1 for v in results.values() if v.get("status") == "success")
        total_count = len(results)
        
        return {
            "visualizations": results,
            "summary": {
                "total": total_count,
                "success": success_count,
                "failed": total_count - success_count
            }
        }
    
    


    def _validate_graph_data(self, data: Dict) -> Dict:
        """Validate and clean knowledge graph data"""
        if not data or "nodes" not in data or "edges" not in data:
            return data
        
        # Create node id set for validation
        node_ids = {node["id"] for node in data["nodes"] if "id" in node}
        
        # Filter out invalid edges (source/target not in nodes)
        valid_edges = [
            edge for edge in data["edges"]
            if edge.get("source") in node_ids and edge.get("target") in node_ids
        ]
        
        # Remove isolated nodes (optional - keeping all nodes usually better for context, but user prompt says avoid isolated)
        # We will keep them for now as per "Extract 10-50 nodes" rule usually implies keeping found entities
        
        data["edges"] = valid_edges
        return data

    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """Parse JSON from LLM response"""
        if not response:
            return None
            
        # Try direct parse
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        
        # Try to find JSON in response
        try:
            # Look for JSON block
            start_markers = ['{', '[']
            end_markers = ['}', ']']
            
            for start_m, end_m in zip(start_markers, end_markers):
                start_idx = response.find(start_m)
                if start_idx != -1:
                    # Find matching end
                    depth = 0
                    for i, char in enumerate(response[start_idx:], start_idx):
                        if char == start_m:
                            depth += 1
                        elif char == end_m:
                            depth -= 1
                            if depth == 0:
                                json_str = response[start_idx:i+1]
                                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        
        return None
