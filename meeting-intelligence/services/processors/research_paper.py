"""
Research Paper Processor - Extract hypotheses, methodology, findings, and conclusions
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

@processor(ScenarioType.RESEARCH_PAPER)
class ResearchPaperProcessor(BaseProcessor):
    """Process research papers, academic documents, and scientific reports"""
    
    def get_scenario(self) -> ScenarioType:
        return ScenarioType.RESEARCH_PAPER
    
    def extract_structured_data(self, document: UniversalDocument) -> Dict[str, Any]:
        logger.info("🔍 Extracting research paper data...")
        prompt = self._get_prompt(document)
        try:
            response = self.llm_service.generate(prompt)
            data = self._parse_json(response)
            logger.info(f"✅ Extracted {len(data.get('findings', []))} findings, {len(data.get('hypotheses', []))} hypotheses")
            return data
        except Exception as e:
            logger.error(f"❌ LLM extraction failed: {e}")
            return {"key_points": [], "hypotheses": [], "methodology": [], "findings": [], "conclusions": [], "concepts": []}
    
    def build_graph(self, data: Dict[str, Any]) -> Graph:
        graph = Graph()
        node_map = {}
        
        # Nodes: Hypotheses
        for i, hyp in enumerate(data.get("hypotheses", [])):
            name = hyp.get('hypothesis', '') if isinstance(hyp, dict) else str(hyp)
            if not name:
                continue
            hid = f"hyp_{i}"
            status = hyp.get('status', 'unknown') if isinstance(hyp, dict) else 'unknown'
            graph.add_node(self.create_node(hid, name[:60], NodeType.HYPOTHESIS, status=status))
            node_map[name] = hid
        
        # Nodes: Methodology
        for i, method in enumerate(data.get("methodology", [])):
            name = method.get('method', '') if isinstance(method, dict) else str(method)
            if not name:
                continue
            mid = f"method_{i}"
            description = method.get('description', '') if isinstance(method, dict) else ''
            graph.add_node(self.create_node(mid, name[:50], NodeType.METHOD, description=description))
            node_map[name] = mid
        
        # Nodes: Findings
        for i, finding in enumerate(data.get("findings", [])):
            name = finding.get('finding', '') if isinstance(finding, dict) else str(finding)
            if not name:
                continue
            fid = f"finding_{i}"
            evidence = finding.get('evidence', '') if isinstance(finding, dict) else ''
            graph.add_node(self.create_node(fid, name[:60], NodeType.FINDING, evidence=evidence))
            node_map[name] = fid
            
            # Edge: Finding -> Hypothesis (supports/contradicts)
            if isinstance(finding, dict) and 'hypothesis' in finding:
                hyp_id = node_map.get(finding.get('hypothesis', ''))
                if hyp_id:
                    status = finding.get('status', 'supports')
                    edge_type = EdgeType.CONTRADICTS if status == 'contradicts' else EdgeType.SUPPORTS
                    graph.add_edge(self.create_edge(fid, hyp_id, edge_type))
        
        # Nodes: Key Concepts
        for i, concept in enumerate(data.get("concepts", [])):
            name = concept.get('name', '') if isinstance(concept, dict) else str(concept)
            if not name or name in node_map:
                continue
            cid = f"concept_{i}"
            definition = concept.get('definition', '') if isinstance(concept, dict) else ''
            graph.add_node(self.create_node(cid, name, NodeType.CONCEPT, definition=definition))
            node_map[name] = cid
        
        # Edges: Concept relationships
        for rel in data.get("relationships", []):
            if isinstance(rel, dict):
                src = node_map.get(rel.get('source', ''))
                tgt = node_map.get(rel.get('target', ''))
                if src and tgt:
                    graph.add_edge(self.create_edge(src, tgt, EdgeType.RELATES_TO, label=rel.get('relation', '')))
        
        return graph

    def generate_summary(self, data: Dict[str, Any]) -> str:
        hypothesis_count = len(data.get("hypotheses", []))
        finding_count = len(data.get("findings", []))
        method_count = len(data.get("methodology", []))
        conclusion_count = len(data.get("conclusions", []))
        
        parts = []
        if hypothesis_count > 0:
            parts.append(f"{hypothesis_count} hypotheses")
        if finding_count > 0:
            parts.append(f"{finding_count} key findings")
        if method_count > 0:
            parts.append(f"{method_count} methodological approaches")
        if conclusion_count > 0:
            parts.append(f"{conclusion_count} conclusions")
            
        if parts:
            return f"Research analysis with {', '.join(parts)}."
        return "Research paper analyzed. Check the knowledge graph for key relationships."

    def _get_prompt(self, doc: UniversalDocument) -> str:
        return f"""You are a research analyst. Extract structured information from this academic/research document.

TEXT:
{doc.raw_text[:8000]}

IMPORTANT: Respond with ONLY valid JSON. Extract as much as you can find:
{{
  "key_points": [
    "Main finding or important point from the research"
  ],
  "hypotheses": [
    {{ "hypothesis": "Research question or hypothesis statement", "status": "supported/rejected/inconclusive" }}
  ],
  "methodology": [
    {{ "method": "Research method used", "description": "How it was applied" }}
  ],
  "findings": [
    {{ "finding": "Key result or discovery", "evidence": "Supporting data or quote", "hypothesis": "Related hypothesis if any" }}
  ],
  "conclusions": [
    {{ "conclusion": "Final interpretation or implication", "significance": "Why this matters" }}
  ],
  "concepts": [
    {{ "name": "Key term or concept", "definition": "Brief definition" }}
  ],
  "relationships": [
    {{ "source": "ConceptA", "target": "ConceptB", "relation": "how they relate" }}
  ],
  "citations": [
    "Author et al. (Year) - brief description"
  ]
}}

Rules:
- Extract ALL hypotheses and findings
- Note research methodology used
- Identify key concepts and their relationships
- If no items found for a category, use empty array []
"""

    def _parse_json(self, text: str) -> Dict[str, Any]:
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        match = re.search(r'\{.*\}', text.strip(), re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError("No JSON found in response")
