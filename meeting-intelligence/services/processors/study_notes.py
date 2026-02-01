"""
Study Notes Processor - Enhanced with comprehensive extraction
"""
import json
import re
from typing import Dict, Any

from services.processors.base import BaseProcessor, sanitize_node_id
from services.processors.factory import processor
from core.types import ScenarioType, NodeType, EdgeType
from core.models import UniversalDocument, Graph
from utils.logger import setup_logger

logger = setup_logger(__name__)

@processor(ScenarioType.STUDY_NOTES)
class StudyNotesProcessor(BaseProcessor):
    """Process study notes and educational content"""
    
    def get_scenario(self) -> ScenarioType:
        return ScenarioType.STUDY_NOTES
    
    def extract_structured_data(self, document: UniversalDocument) -> Dict[str, Any]:
        logger.info("🔍 Extracting concepts from notes...")
        prompt = self._get_prompt(document)
        try:
            response = self.llm_service.generate(prompt)
            data = self._parse_json(response)
            logger.info(f"✅ Extracted {len(data.get('concepts', []))} concepts, {len(data.get('definitions', []))} definitions")
            return data
        except Exception as e:
            logger.error(f"❌ LLM extraction failed: {e}")
            return {"concepts": [], "definitions": [], "examples": [], "formulas": [], "key_points": []}
    
    def build_graph(self, data: Dict[str, Any]) -> Graph:
        graph = Graph()
        try:
            logger.info("  → Building graph from structured data...")
            
            # Nodes: Concepts
            concept_map = {}
            concepts = data.get("concepts", [])
            logger.info(f"    - Processing {len(concepts)} concepts")
            
            for c in concepts:
                try:
                    name = c.get('name', '') if isinstance(c, dict) else str(c)
                    if not name:
                        logger.warning(f"    ⚠️ Skipping concept without name: {c}")
                        continue
                        
                    node_id_raw = sanitize_node_id(name)
                    if not node_id_raw:
                        logger.warning(f"    ⚠️ Skipping concept with invalid ID ({name})")
                        continue
                        
                    cid = f"con_{node_id_raw}"
                    definition = c.get('definition', '') if isinstance(c, dict) else ''
                    category = c.get('category', 'General') if isinstance(c, dict) else 'General'
                    
                    node = self.create_node(cid, name, NodeType.CONCEPT, definition=definition, category=category)
                    graph.add_node(node)
                    concept_map[name] = cid
                    # Also map lowercase/sanitized version for loose matching
                    concept_map[name.lower()] = cid
                except Exception as e:
                    logger.error(f"    ❌ Failed to create node for concept {c}: {e}")

            # Additional concept nodes from definitions
            definitions = data.get("definitions", [])
            if definitions:
                logger.info(f"    - Processing {len(definitions)} definitions")
                for d in definitions:
                    try:
                        term = d.get('term', '') if isinstance(d, dict) else str(d)
                        if not term: 
                            continue
                            
                        # If not already added as a concept
                        if term not in concept_map and term.lower() not in concept_map:
                            node_id_raw = sanitize_node_id(term)
                            if not node_id_raw: continue
                                
                            did = f"def_{node_id_raw}"
                            meaning = d.get('meaning', '') if isinstance(d, dict) else ''
                            
                            node = self.create_node(did, term, NodeType.CONCEPT, definition=meaning)
                            graph.add_node(node)
                            concept_map[term] = did
                            concept_map[term.lower()] = did
                    except Exception as e:
                         logger.error(f"    ❌ Failed to create definition node {d}: {e}")
                
            # Edges: Relationships
            rels = data.get("relationships", [])
            logger.info(f"    - Processing {len(rels)} relationships")
            
            for rel in rels:
                if isinstance(rel, dict):
                    src_name = rel.get('source', '')
                    tgt_name = rel.get('target', '')
                    
                    # Try exact then lowercase match
                    src = concept_map.get(src_name) or concept_map.get(src_name.lower())
                    tgt = concept_map.get(tgt_name) or concept_map.get(tgt_name.lower())
                    
                    if src and tgt:
                        edge = self.create_edge(src, tgt, EdgeType.RELATES_TO, label=rel.get('relation', 'relates to'))
                        graph.add_edge(edge)
                    else:
                        logger.debug(f"    ⚠️ Missing node for edge: {src_name} -> {tgt_name} (Found: Src={bool(src)}, Tgt={bool(tgt)})")
            
            logger.info(f"  ✅ Graph built: {len(graph.nodes)} nodes, {len(graph.edges)} connections")
            
        except Exception as e:
            logger.error(f"❌ Critical error in build_graph: {e}", exc_info=True)
            # Return empty or partial graph instead of crashing
            
        return graph

    def generate_summary(self, data: Dict[str, Any]) -> str:
        concept_count = len(data.get("concepts", []))
        definition_count = len(data.get("definitions", []))
        example_count = len(data.get("examples", []))
        formula_count = len(data.get("formulas", []))
        
        parts = []
        if concept_count > 0:
            parts.append(f"{concept_count} key concepts")
        if definition_count > 0:
            parts.append(f"{definition_count} technical definitions")
        if example_count > 0:
            parts.append(f"{example_count} examples")
        if formula_count > 0:
            parts.append(f"{formula_count} formulas/rules")
            
        if parts:
            return f"Study notes containing {', '.join(parts)}."
        return "Study notes analyzed. Check the knowledge graph for extracted relationships."

    def _get_prompt(self, doc: UniversalDocument) -> str:
        return f"""You are an educational content analyzer. Extract structured information from these study notes.

CONTENT:
{doc.raw_text[:8000]}

IMPORTANT: Respond with ONLY valid JSON. Extract as much as you can find:
{{
  "key_points": [
    "Main takeaway or important point 1",
    "Main takeaway or important point 2"
  ],
  "concepts": [
    {{ "name": "Concept Name", "definition": "Clear explanation", "category": "Subject/Chapter" }}
  ],
  "definitions": [
    {{ "term": "Technical Term", "meaning": "What it means" }}
  ],
  "examples": [
    {{ "concept": "Related Concept", "example": "Practical example described" }}
  ],
  "formulas": [
    {{ "name": "Formula/Rule Name", "formula": "The formula or rule", "usage": "When to use it" }}
  ],
  "relationships": [
    {{ "source": "ConceptA", "target": "ConceptB", "relation": "how they relate (e.g., is part of, depends on)" }}
  ]
}}

Rules:
- Extract ALL concepts mentioned, even brief ones
- Include definitions for technical terms
- Note relationships between concepts
- If no items found for a category, use empty array []
"""

    def _parse_json(self, text: str) -> Dict[str, Any]:
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        match = re.search(r'\{.*\}', text.strip(), re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError("No JSON found in response")
