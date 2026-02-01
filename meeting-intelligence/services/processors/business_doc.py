"""
Business Document Processor - Enhanced with objectives, strategies, and recommendations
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

@processor(ScenarioType.BUSINESS_DOC)
class BusinessDocProcessor(BaseProcessor):
    """Process business documents (reports, memos, proposals, contracts)"""
    
    def get_scenario(self) -> ScenarioType:
        return ScenarioType.BUSINESS_DOC
    
    def extract_structured_data(self, document: UniversalDocument) -> Dict[str, Any]:
        logger.info("🔍 Extracting business document data...")
        prompt = self._get_prompt(document)
        try:
            response = self.llm_service.generate(prompt)
            data = self._parse_json(response)
            logger.info(f"✅ Extracted {len(data.get('objectives', []))} objectives, {len(data.get('strategies', []))} strategies")
            return data
        except Exception as e:
            logger.error(f"❌ LLM extraction failed: {e}")
            return {"key_points": [], "objectives": [], "strategies": [], "recommendations": [], "stakeholders": []}
    
    def build_graph(self, data: Dict[str, Any]) -> Graph:
        graph = Graph()
        node_map = {}
        
        # Nodes: Objectives
        for i, obj in enumerate(data.get("objectives", [])):
            name = obj.get('objective', '') if isinstance(obj, dict) else str(obj)
            if not name:
                continue
            oid = f"obj_{sanitize_node_id(name[:30])}"
            priority = obj.get('priority', 'medium') if isinstance(obj, dict) else 'medium'
            timeline = obj.get('timeline', '') if isinstance(obj, dict) else ''
            graph.add_node(self.create_node(oid, name[:50], NodeType.OBJECTIVE, priority=priority, timeline=timeline))
            node_map[name] = oid
        
        # Nodes: Strategies
        for i, strat in enumerate(data.get("strategies", [])):
            name = strat.get('strategy', '') if isinstance(strat, dict) else str(strat)
            if not name:
                continue
            sid = f"strat_{sanitize_node_id(name[:30])}"
            rationale = strat.get('rationale', '') if isinstance(strat, dict) else ''
            graph.add_node(self.create_node(sid, name[:50], NodeType.STRATEGY, rationale=rationale))
            node_map[name] = sid
        
        # Nodes: Stakeholders
        for party in data.get("stakeholders", data.get("parties", [])):
            name = party.get('name', '') if isinstance(party, dict) else str(party)
            if not name:
                continue
            pid = f"stakeholder_{sanitize_node_id(name)}"
            role = party.get('role', '') if isinstance(party, dict) else ''
            graph.add_node(self.create_node(pid, name, NodeType.PERSON, role=role))
            node_map[name] = pid
        
        # Nodes: Recommendations as actions
        for i, rec in enumerate(data.get("recommendations", [])):
            name = rec.get('recommendation', '') if isinstance(rec, dict) else str(rec)
            if not name:
                continue
            rid = f"rec_{i}"
            priority = rec.get('priority', 'medium') if isinstance(rec, dict) else 'medium'
            impact = rec.get('impact', '') if isinstance(rec, dict) else ''
            graph.add_node(self.create_node(rid, name[:50], NodeType.ACTION, priority=priority, impact=impact))
        
        # Edges: Strategy -> Objective (achieves)
        for strat in data.get("strategies", []):
            if isinstance(strat, dict) and 'objective' in strat:
                src = node_map.get(strat.get('strategy', ''))
                tgt = node_map.get(strat.get('objective', ''))
                if src and tgt:
                    graph.add_edge(self.create_edge(src, tgt, EdgeType.ACHIEVES))

        return graph

    def generate_summary(self, data: Dict[str, Any]) -> str:
        objective_count = len(data.get("objectives", []))
        strategy_count = len(data.get("strategies", []))
        rec_count = len(data.get("recommendations", []))
        stakeholder_count = len(data.get("stakeholders", data.get("parties", [])))
        
        parts = []
        if objective_count > 0:
            parts.append(f"{objective_count} business objectives")
        if strategy_count > 0:
            parts.append(f"{strategy_count} strategies")
        if rec_count > 0:
            parts.append(f"{rec_count} recommendations")
        if stakeholder_count > 0:
            parts.append(f"{stakeholder_count} stakeholders")
            
        if parts:
            return f"Business analysis with {', '.join(parts)}."
        return "Business document analyzed. Check the flow view for insights."

    def _get_prompt(self, doc: UniversalDocument) -> str:
        return f"""You are a business analyst. Extract structured information from this business document.

TEXT:
{doc.raw_text[:8000]}

IMPORTANT: Respond with ONLY valid JSON. Extract as much as you can find:
{{
  "key_points": [
    "Main business point or takeaway"
  ],
  "objectives": [
    {{ "objective": "Business goal or objective", "priority": "high/medium/low", "timeline": "Target timeframe" }}
  ],
  "strategies": [
    {{ "strategy": "Proposed approach or strategy", "rationale": "Why this approach", "objective": "Related objective" }}
  ],
  "metrics": [
    {{ "metric": "KPI or metric name", "target": "Target value", "current": "Current value if known" }}
  ],
  "stakeholders": [
    {{ "name": "Person or team name", "role": "Their role", "interest": "Their stake/interest" }}
  ],
  "recommendations": [
    {{ "recommendation": "Suggested action", "priority": "high/medium/low", "impact": "Expected outcome" }}
  ],
  "dates": [
    "Important dates mentioned"
  ]
}}

Rules:
- Extract ALL objectives and strategies
- Identify stakeholders and their roles
- Note any recommendations or action items
- If no items found for a category, use empty array []
"""

    def _parse_json(self, text: str) -> Dict[str, Any]:
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        match = re.search(r'\{.*\}', text.strip(), re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError("No JSON found in response")
