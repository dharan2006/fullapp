"""
Project Plan Processor - Enhanced with tasks, risks, and dependencies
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

@processor(ScenarioType.PROJECT_PLAN)
class ProjectPlanProcessor(BaseProcessor):
    """Process project plans and timelines"""
    
    def get_scenario(self) -> ScenarioType:
        return ScenarioType.PROJECT_PLAN
    
    def extract_structured_data(self, document: UniversalDocument) -> Dict[str, Any]:
        logger.info("🔍 Extracting project data...")
        prompt = self._get_prompt(document)
        try:
            response = self.llm_service.generate(prompt)
            data = self._parse_json(response)
            logger.info(f"✅ Extracted {len(data.get('milestones', []))} milestones, {len(data.get('tasks', []))} tasks, {len(data.get('risks', []))} risks")
            return data
        except Exception as e:
            logger.error(f"❌ LLM extraction failed: {e}")
            return {"milestones": [], "tasks": [], "dependencies": [], "risks": [], "key_points": []}
    
    def build_graph(self, data: Dict[str, Any]) -> Graph:
        graph = Graph()
        
        node_map = {}
        
        # Nodes: Milestones
        for m in data.get("milestones", []):
            name = m.get('name', '') if isinstance(m, dict) else str(m)
            if not name:
                continue
            mid = f"milestone_{sanitize_node_id(name)}"
            date = m.get('target_date', m.get('date', '')) if isinstance(m, dict) else ''
            status = m.get('status', 'pending') if isinstance(m, dict) else 'pending'
            graph.add_node(self.create_node(mid, name, NodeType.MILESTONE, date=date, status=status))
            node_map[name] = mid
        
        # Nodes: Tasks
        for t in data.get("tasks", []):
            task_name = t.get('task', '') if isinstance(t, dict) else str(t)
            if not task_name:
                continue
            tid = f"task_{sanitize_node_id(task_name)}"
            owner = t.get('owner', 'Unassigned') if isinstance(t, dict) else 'Unassigned'
            priority = t.get('priority', 'medium') if isinstance(t, dict) else 'medium'
            deadline = t.get('deadline', '') if isinstance(t, dict) else ''
            graph.add_node(self.create_node(tid, task_name, NodeType.TASK, owner=owner, priority=priority, deadline=deadline))
            node_map[task_name] = tid
        
        # Nodes: Risks
        for r in data.get("risks", []):
            risk_name = r.get('risk', '') if isinstance(r, dict) else str(r)
            if not risk_name:
                continue
            rid = f"risk_{sanitize_node_id(risk_name[:30])}"
            impact = r.get('impact', 'medium') if isinstance(r, dict) else 'medium'
            mitigation = r.get('mitigation', '') if isinstance(r, dict) else ''
            graph.add_node(self.create_node(rid, risk_name[:50], NodeType.RISK, impact=impact, mitigation=mitigation))
            node_map[risk_name] = rid
        
        # Edges: Dependencies
        for dep in data.get("dependencies", []):
            if isinstance(dep, dict):
                task = dep.get('task', '')
                depends_on = dep.get('depends_on', '')
                dep_type = dep.get('type', 'blocks')
                
                src = node_map.get(depends_on)
                tgt = node_map.get(task)
                if src and tgt:
                    edge_type = EdgeType.BLOCKS if dep_type == 'blocks' else EdgeType.ENABLES
                    graph.add_edge(self.create_edge(src, tgt, edge_type))
        
        # Also handle inline milestone dependencies
        for m in data.get("milestones", []):
            if isinstance(m, dict) and 'dependencies' in m:
                tgt = node_map.get(m.get('name', ''))
                for dep_name in m.get('dependencies', []):
                    src = node_map.get(dep_name)
                    if src and tgt:
                        graph.add_edge(self.create_edge(src, tgt, EdgeType.BLOCKS))

        return graph

    def generate_summary(self, data: Dict[str, Any]) -> str:
        milestone_count = len(data.get("milestones", []))
        task_count = len(data.get("tasks", []))
        risk_count = len(data.get("risks", []))
        
        parts = []
        if milestone_count > 0:
            parts.append(f"{milestone_count} milestones")
        if task_count > 0:
            parts.append(f"{task_count} tasks")
        if risk_count > 0:
            parts.append(f"{risk_count} identified risks")
            
        if parts:
            return f"Project plan with {', '.join(parts)}."
        return "Project plan analyzed. Check the flow view for structure."

    def _get_prompt(self, doc: UniversalDocument) -> str:
        return f"""You are a project management analyst. Extract structured project information.

TEXT:
{doc.raw_text[:8000]}

IMPORTANT: Respond with ONLY valid JSON. Extract as much as you can find:
{{
  "key_points": [
    "Main project objective or key point"
  ],
  "milestones": [
    {{ "name": "Milestone Name", "target_date": "Expected date or timeframe", "status": "pending/in_progress/complete" }}
  ],
  "tasks": [
    {{ "task": "Task description", "owner": "Responsible person/team", "deadline": "Due date", "priority": "high/medium/low" }}
  ],
  "dependencies": [
    {{ "task": "Task Name", "depends_on": "Prerequisite task", "type": "blocks" }}
  ],
  "risks": [
    {{ "risk": "Risk description", "impact": "high/medium/low", "mitigation": "How to handle it" }}
  ],
  "resources": [
    "Team member or resource name"
  ]
}}

Rules:
- Extract ALL tasks and milestones mentioned
- Identify dependencies between tasks
- Note any risks or blockers mentioned
- If no items found for a category, use empty array []
"""

    def _parse_json(self, text: str) -> Dict[str, Any]:
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        match = re.search(r'\{.*\}', text.strip(), re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError("No JSON found in response")
