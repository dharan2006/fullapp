"""
Meeting Processor - Handles meeting transcript analysis
"""
import json
import re
from typing import Dict, Any, List

from services.processors.base import BaseProcessor, sanitize_node_id
from services.processors.factory import processor
from core.types import ScenarioType, NodeType, EdgeType
from core.models import UniversalDocument, Graph
from utils.logger import setup_logger

logger = setup_logger(__name__)

@processor(ScenarioType.MEETING)
class MeetingProcessor(BaseProcessor):
    """Process meeting transcripts"""
    
    def get_scenario(self) -> ScenarioType:
        return ScenarioType.MEETING
    
    def extract_structured_data(self, document: UniversalDocument) -> Dict[str, Any]:
        logger.info("🔍 Extracting meeting data with LLM...")
        prompt = self._get_prompt(document)
        try:
            response = self.llm_service.generate(prompt)
            return self._parse_json(response)
        except Exception as e:
            logger.error(f"❌ LLM extraction failed: {e}")
            return {"participants": [], "action_items": [], "decisions": [], "key_topics": []}
    


    def generate_summary(self, data: Dict[str, Any]) -> str:
        parts = []
        if data.get("participants"):
            parts.append(f"Meeting with {', '.join(data['participants'])}")
        if data.get("decisions"):
            parts.append(f"Made {len(data['decisions'])} key decisions")
        return ". ".join(parts) + "."

    def _get_prompt(self, doc: UniversalDocument) -> str:
        return f"""Analyze this MEETING TRANSCRIPT.

TRANSCRIPT:
{doc.raw_text[:6000]}

OUTPUT STRICT JSON:
{{
  "participants": ["Name1", "Name2"],
  "key_topics": ["Topic1", "Topic2"],
  "decisions": [ {{ "decision": "...", "rationale": "..." }} ],
  "action_items": [ {{ "task": "...", "assigned_to": "PersonName", "deadline": "Date" }} ]
}}
"""

    def _parse_json(self, text: str) -> Dict[str, Any]:
        # 1. Try cleaning markdown code blocks
        clean_text = re.sub(r'```json\s*', '', text)
        clean_text = re.sub(r'```\s*', '', clean_text)
        
        # 2. Try finding the First outer-most JSON object
        # This regex looks for { ... } across lines
        match = re.search(r'\{.*\}', clean_text.strip(), re.DOTALL)
        
        if match:
            json_str = match.group()
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                logger.warning(f"⚠️ JSON parsing failed on first attempt: {e}. Retrying with strict cleaning.")
                # Fallback: sometimes LLMs produce bad newlines or trailing commas
                # Minimal fallback for now
                pass

        # 3. Last ditch: try loading the whole text if it looks like JSON
        try:
            return json.loads(clean_text)
        except:
            pass
            
        # Log the raw text to see what went wrong
        logger.error(f"❌ Failed to parse JSON. Raw LLM output:\n{text[:500]}...")
        raise ValueError("No JSON struct found in response")

    def build_graph(self, data: Dict[str, Any]) -> Graph:
        logger.info("🕸️ Building meeting knowledge graph...")
        graph = Graph()
        
        try:
            # Nodes: People
            people_map = {}
            for p in data.get("participants", []):
                if not p: continue
                nid = f"person_{sanitize_node_id(p)}"
                graph.add_node(self.create_node(nid, p, NodeType.PERSON))
                people_map[p] = nid
                people_map[p.lower()] = nid
                
            # Nodes: Topics
            for t in data.get("key_topics", []):
                if not t: continue
                nid = f"topic_{sanitize_node_id(t)}"
                graph.add_node(self.create_node(nid, t, NodeType.TOPIC))
                
            # Nodes: Tasks
            for i, item in enumerate(data.get("action_items", [])):
                task_desc = item.get("task", f"Task {i+1}")
                tid = f"task_{i}"
                graph.add_node(self.create_node(tid, task_desc, NodeType.TASK))
                
                # Edge: Assigned To
                owner = item.get("assigned_to")
                if owner:
                    target_id = people_map.get(owner) or people_map.get(owner.lower())
                    if target_id:
                        graph.add_edge(self.create_edge(tid, target_id, EdgeType.ASSIGNED_TO))
                    
            # Nodes: Decisions
            for i, dec in enumerate(data.get("decisions", [])):
                decision_text = dec.get("decision", f"Decision {i+1}")
                did = f"dec_{i}"
                graph.add_node(self.create_node(did, decision_text, NodeType.DECISION))
                
            logger.info(f"  ✅ Graph built: {len(graph.nodes)} nodes")
            
        except Exception as e:
            logger.error(f"❌ Error building graph: {e}")
            
        return graph
