import ollama
import json
import re
from typing import List, Dict
from models.schemas import ChunkData, TimeBlockAnalysis, ActionItem, Decision, TimelineEvent, MeetingMetadata, GraphNode, GraphEdge
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)

class LLMService:
    def __init__(self):
        self.model = settings.OLLAMA_MODEL
        self.base_url = settings.OLLAMA_BASE_URL
        logger.info(f"🤖 Initializing LLM Service with model: {self.model}")
        logger.info(f"🤖 LLM Service Initialized (Lazy connection to {self.base_url})")

    @property
    def max_retries(self):
        return getattr(settings, 'LLM_MAX_RETRIES', 2)

    def generate(self, prompt: str) -> str:
        """Generic generation method"""
        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={"temperature": 0.2}
            )
            return response['response'].strip()
        except Exception as e:
            logger.error(f"LLM Generation failed: {e}")
            raise

    def classify_meeting_type(self, sample_text: str) -> str:
        """Classify meeting type from sample text"""
        try:
            prompt = f"""Analyze this meeting transcript and classify it into ONE category.

TRANSCRIPT SAMPLE:
{sample_text[:800]}

Choose the MOST APPROPRIATE category:
- Team Standup
- Project Planning
- Client Meeting
- Board Meeting
- Training Session
- Interview
- Sales Call
- Brainstorming
- General Discussion

Respond with ONLY the category name."""
            
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={"temperature": 0.1, "num_predict": 20}
            )
            meeting_type = response['response'].strip()
            return meeting_type if meeting_type else "General Discussion"
        except Exception as e:
            logger.error(f"Failed to classify meeting type: {e}")
            return "General Discussion"

    def extract_metadata(self, raw_text: str, scenario: str = "meeting") -> MeetingMetadata:
        """Extract metadata from raw transcript text"""
        logger.info("🔍 Extracting document metadata...")
        
        # Regex Extraction with improved patterns
        date_match = re.search(r'Date:\s*(.+?)(?:\n|$)', raw_text, re.IGNORECASE)
        room_match = re.search(r'(?:Room|Title|Subject|Document)(?:\s+Name)?:\s*(.+?)(?:\n|$)', raw_text, re.IGNORECASE)
        participants_match = re.search(r'(?:Participants?|Authors?|By):\s*(.+?)(?:\n|$)', raw_text, re.IGNORECASE)
        
        date = date_match.group(1).strip() if date_match else "Unknown"
        room_name = room_match.group(1).strip() if room_match else "Unknown"
        participants_str = participants_match.group(1).strip() if participants_match else ""
        
        # Better participant parsing
        participants = []
        if participants_str:
            parts = re.split(r',|\s{2,}', participants_str)
            participants = [p.strip() for p in parts if p.strip()]
        
        logger.info(f"✅ Extracted: Date={date}, Title={room_name}, Authors={len(participants)}")
        
        # Executive Summary via LLM - tailored to scenario
        summary = "Summary unavailable"
        try:
            summary_text = raw_text[:2500]
            if len(raw_text) > 4000:
                summary_text += "\n...\n" + raw_text[-1500:]

            summary_prompts = {
                "meeting": "Write a brief executive summary (2-3 sentences) focusing on main decisions and action items.",
                "study_notes": "Write a brief summary (2-3 sentences) of the key concepts and learning points covered.",
                "project_plan": "Write a brief summary (2-3 sentences) of the project objectives and key milestones.",
                "research_paper": "Write a brief summary (2-3 sentences) of the hypothesis, methodology, and key findings.",
                "business_document": "Write a brief summary (2-3 sentences) of the business objectives and recommendations."
            }

            prompt = f"""Analyze this document and generate a SHORT Summary.

DOCUMENT:
{summary_text}

INSTRUCTIONS:
{summary_prompts.get(scenario, summary_prompts['meeting'])}
- Write a concise paragraph (approx 50-75 words).
- Sound professional and direct.
- Do NOT use bullet points."""
            
            response = ollama.generate(
                model=self.model, 
                prompt=prompt, 
                options={"temperature": 0.3, "num_predict": 100}
            )
            summary = response['response'].strip()
        except Exception as e:
            logger.error(f"❌ Failed to generate summary: {e}")
            
        return MeetingMetadata(
            date=date,
            room_name=room_name,
            participants=participants,
            executive_summary=summary
        )

    def _get_scenario_prompt(self, text: str, chunk: ChunkData, scenario: str) -> str:
        """Get scenario-specific prompt for analysis"""
        
        base_context = f"""You are an intelligent document analysis engine.
Analyze the following text and extract structured information.

INPUT TEXT:
{text}

TIME RANGE: {chunk.start_time} - {chunk.end_time}
"""

        prompts = {
            "meeting": f"""{base_context}

SCENARIO: Meeting Transcript Analysis
Extract: Topics discussed, action items assigned, decisions made, key discussion points.

OUTPUT STRICT JSON (no explanation, ONLY valid JSON):
{{
  "time_range": "{chunk.start_time} - {chunk.end_time}",
  "main_topic": "Main topic discussed in this section",
  "key_points": ["Key point 1", "Key point 2"],
  "action_items": [
    {{"task": "Specific task to do", "assigned_to": "Person responsible", "deadline": "Due date or N/A"}}
  ],
  "decisions": [
    {{"decision": "Decision made", "rationale": "Why this was decided"}}
  ],
  "timeline_events": [],
  "graph_data": {{
    "nodes": [
      {{"id": "person_john", "label": "John", "type": "PERSON"}},
      {{"id": "task_1", "label": "Complete report", "type": "TASK"}}
    ],
    "edges": [
      {{"source": "person_john", "target": "task_1", "relation": "ASSIGNED_TO"}}
    ]
  }}
}}""",

            "study_notes": f"""{base_context}

SCENARIO: Study Notes & Educational Content Analysis
Extract: Core concepts, definitions, examples, formulas, and how concepts relate to each other.

OUTPUT STRICT JSON (no explanation, ONLY valid JSON):
{{
  "time_range": "{chunk.start_time} - {chunk.end_time}",
  "main_topic": "Main subject or chapter being covered",
  "key_points": ["Concept 1: explanation", "Concept 2: explanation"],
  "concepts": [
    {{"name": "Concept name", "definition": "What it means", "category": "Category/Subject"}}
  ],
  "definitions": [
    {{"term": "Technical term", "meaning": "Clear definition"}}
  ],
  "examples": [
    {{"concept": "Related concept", "example": "Practical example given"}}
  ],
  "formulas": [
    {{"name": "Formula name", "formula": "The formula/rule", "usage": "When to use it"}}
  ],
  "graph_data": {{
    "nodes": [
      {{"id": "concept_1", "label": "Microcontroller", "type": "CONCEPT"}},
      {{"id": "concept_2", "label": "CPU", "type": "CONCEPT"}},
      {{"id": "concept_3", "label": "Memory", "type": "CONCEPT"}}
    ],
    "edges": [
      {{"source": "concept_1", "target": "concept_2", "relation": "CONTAINS"}},
      {{"source": "concept_1", "target": "concept_3", "relation": "CONTAINS"}}
    ]
  }}
}}""",

            "project_plan": f"""{base_context}

SCENARIO: Project Plan & Task Management Analysis
Extract: Milestones, tasks, dependencies, timelines, resources needed, and risks.

OUTPUT STRICT JSON (no explanation, ONLY valid JSON):
{{
  "time_range": "{chunk.start_time} - {chunk.end_time}",
  "main_topic": "Project phase or section",
  "key_points": ["Key objective 1", "Key objective 2"],
  "milestones": [
    {{"name": "Milestone name", "target_date": "Expected date", "status": "pending/complete"}}
  ],
  "tasks": [
    {{"task": "Task description", "owner": "Responsible person/team", "deadline": "Due date", "priority": "high/medium/low"}}
  ],
  "dependencies": [
    {{"task": "Task name", "depends_on": "Prerequisite task", "type": "blocks/enables"}}
  ],
  "risks": [
    {{"risk": "Risk description", "impact": "high/medium/low", "mitigation": "How to handle"}}
  ],
  "graph_data": {{
    "nodes": [
      {{"id": "milestone_1", "label": "Launch Phase", "type": "MILESTONE"}},
      {{"id": "task_1", "label": "Design Review", "type": "TASK"}}
    ],
    "edges": [
      {{"source": "task_1", "target": "milestone_1", "relation": "PART_OF"}}
    ]
  }}
}}""",

            "research_paper": f"""{base_context}

SCENARIO: Research Paper Analysis
Extract: Hypotheses, methodology, findings, conclusions, and key citations.

OUTPUT STRICT JSON (no explanation, ONLY valid JSON):
{{
  "time_range": "{chunk.start_time} - {chunk.end_time}",
  "main_topic": "Section or chapter being analyzed",
  "key_points": ["Key finding 1", "Key finding 2"],
  "hypotheses": [
    {{"hypothesis": "Research question or hypothesis", "status": "supported/rejected/inconclusive"}}
  ],
  "methodology": [
    {{"method": "Research method used", "description": "How it was applied"}}
  ],
  "findings": [
    {{"finding": "Key result discovered", "evidence": "Supporting data or reference"}}
  ],
  "conclusions": [
    {{"conclusion": "Final interpretation", "implication": "What this means"}}
  ],
  "graph_data": {{
    "nodes": [
      {{"id": "hypothesis_1", "label": "Main Hypothesis", "type": "HYPOTHESIS"}},
      {{"id": "finding_1", "label": "Result A", "type": "FINDING"}}
    ],
    "edges": [
      {{"source": "finding_1", "target": "hypothesis_1", "relation": "SUPPORTS"}}
    ]
  }}
}}""",

            "business_document": f"""{base_context}

SCENARIO: Business Document Analysis
Extract: Business objectives, strategies, metrics/KPIs, stakeholders, and recommendations.

OUTPUT STRICT JSON (no explanation, ONLY valid JSON):
{{
  "time_range": "{chunk.start_time} - {chunk.end_time}",
  "main_topic": "Section or topic being discussed",
  "key_points": ["Key business point 1", "Key business point 2"],
  "objectives": [
    {{"objective": "Business goal", "priority": "high/medium/low", "timeline": "Target timeframe"}}
  ],
  "strategies": [
    {{"strategy": "Proposed approach", "rationale": "Why this approach"}}
  ],
  "metrics": [
    {{"metric": "KPI name", "target": "Target value", "current": "Current value if known"}}
  ],
  "stakeholders": [
    {{"name": "Stakeholder/Team name", "role": "Their role", "interest": "Their interest/stake"}}
  ],
  "recommendations": [
    {{"recommendation": "Suggested action", "impact": "Expected outcome", "priority": "high/medium/low"}}
  ],
  "graph_data": {{
    "nodes": [
      {{"id": "objective_1", "label": "Revenue Growth", "type": "OBJECTIVE"}},
      {{"id": "strategy_1", "label": "Market Expansion", "type": "STRATEGY"}}
    ],
    "edges": [
      {{"source": "strategy_1", "target": "objective_1", "relation": "ACHIEVES"}}
    ]
  }}
}}"""
        }

        return prompts.get(scenario, prompts['meeting'])

    def analyze_chunk(self, chunk: ChunkData, scenario: str = "meeting", source_type: str = "upload") -> TimeBlockAnalysis:
        logger.info(f"🔍 Analyzing chunk {chunk.chunk_id}: {chunk.start_time} - {chunk.end_time} (Scenario: {scenario})")
        lines_text = "\n".join([f"[{line.timestamp}] {line.speaker}: {line.text}" for line in chunk.lines])
        
        # Get scenario-specific prompt
        prompt = self._get_scenario_prompt(lines_text, chunk, scenario)
        
        try:
            response = ollama.generate(
                model=self.model, 
                prompt=prompt, 
                options={"temperature": 0.2, "num_predict": 4000}
            )
            response_text = response['response'].strip()
            
            # Clean markdown blocks
            response_text = re.sub(r'```json\s*', '', response_text)
            response_text = re.sub(r'```\s*', '', response_text)
            response_text = response_text.strip()
            
            # Extract JSON object
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                
                # Validate and process data based on scenario
                data = self._validate_analysis_data(data, chunk, scenario)
                
                # Parse Graph Data
                g_nodes = []
                g_edges = []
                if 'graph_data' in data and data['graph_data']:
                    gd = data['graph_data']
                    for n in gd.get('nodes', []):
                        if n.get('id') and n.get('label'):
                            g_nodes.append(GraphNode(
                                id=n.get('id'), 
                                label=n.get('label'), 
                                type=n.get('type', 'CONCEPT')
                            ))
                    for e in gd.get('edges', []):
                        if e.get('source') and e.get('target'):
                            g_edges.append(GraphEdge(
                                source=e.get('source'), 
                                target=e.get('target'), 
                                relation=e.get('relation', 'RELATES_TO')
                            ))
                
                logger.info(f"✅ Chunk {chunk.chunk_id} analyzed: {len(g_nodes)} nodes, {len(g_edges)} edges")

                return TimeBlockAnalysis(
                    time_range=data.get('time_range', f"{chunk.start_time} - {chunk.end_time}"),
                    main_topic=data.get('main_topic', 'Analysis'),
                    key_points=data.get('key_points', []),
                    action_items=[ActionItem(**item) for item in data.get('action_items', [])],
                    decisions=[Decision(**dec) for dec in data.get('decisions', [])],
                    timeline_events=[TimelineEvent(**event) for event in data.get('timeline_events', [])],
                    meeting_metadata=None,
                    graph_nodes=g_nodes,
                    graph_edges=g_edges,
                    # Store scenario-specific data
                    extra_data={
                        'scenario': scenario,
                        'concepts': data.get('concepts', []),
                        'definitions': data.get('definitions', []),
                        'examples': data.get('examples', []),
                        'formulas': data.get('formulas', []),
                        'milestones': data.get('milestones', []),
                        'tasks': data.get('tasks', []),
                        'dependencies': data.get('dependencies', []),
                        'risks': data.get('risks', []),
                        'hypotheses': data.get('hypotheses', []),
                        'methodology': data.get('methodology', []),
                        'findings': data.get('findings', []),
                        'conclusions': data.get('conclusions', []),
                        'objectives': data.get('objectives', []),
                        'strategies': data.get('strategies', []),
                        'metrics': data.get('metrics', []),
                        'stakeholders': data.get('stakeholders', []),
                        'recommendations': data.get('recommendations', [])
                    }
                )
            
            logger.warning(f"⚠️ No valid JSON found in response for chunk {chunk.chunk_id}")
            return self._create_fallback_analysis(chunk, scenario)
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON parsing failed for chunk {chunk.chunk_id}: {e}")
            return self._create_fallback_analysis(chunk, scenario)
        except Exception as e:
            logger.error(f"❌ LLM analysis failed for chunk {chunk.chunk_id}: {e}")
            return self._create_fallback_analysis(chunk, scenario)

    def _validate_analysis_data(self, data: dict, chunk: ChunkData, scenario: str) -> dict:
        """Validate and clean analysis data structure"""
        validated = {
            'time_range': data.get('time_range', f"{chunk.start_time} - {chunk.end_time}"),
            'main_topic': data.get('main_topic', 'Analysis'),
            'key_points': [
                (k.get('point', k.get('description', str(k))) if isinstance(k, dict) else str(k))
                for k in (data.get('key_points', []) if isinstance(data.get('key_points'), list) else [])
            ],
            'graph_data': data.get('graph_data', {'nodes': [], 'edges': []})
        }
        
        # Common fields (for meeting compatibility)
        validated['action_items'] = [
            {
                'task': item.get('task', ''),
                'assigned_to': item.get('assigned_to', 'Unassigned'),
                'deadline': item.get('deadline', 'Not specified')
            }
            for item in (data.get('action_items', []) if isinstance(data.get('action_items'), list) else [])
            if isinstance(item, dict) and item.get('task')
        ]
        
        validated['decisions'] = [
            {
                'decision': dec.get('decision', ''),
                'rationale': dec.get('rationale', 'Not specified')
            }
            for dec in (data.get('decisions', []) if isinstance(data.get('decisions'), list) else [])
            if isinstance(dec, dict) and dec.get('decision')
        ]
        
        validated['timeline_events'] = []
        
        # Pass through scenario-specific fields
        scenario_fields = {
            'study_notes': ['concepts', 'definitions', 'examples', 'formulas'],
            'project_plan': ['milestones', 'tasks', 'dependencies', 'risks'],
            'research_paper': ['hypotheses', 'methodology', 'findings', 'conclusions'],
            'business_document': ['objectives', 'strategies', 'metrics', 'stakeholders', 'recommendations']
        }
        
        for field in scenario_fields.get(scenario, []):
            if field in data and isinstance(data[field], list):
                validated[field] = data[field]
        
        return validated

    def _create_fallback_analysis(self, chunk: ChunkData, scenario: str = "meeting") -> TimeBlockAnalysis:
        """Create a basic analysis when LLM fails"""
        speakers = list(set([line.speaker for line in chunk.lines]))
        sample_text = " ".join([line.text for line in chunk.lines[:3]])[:100]
        
        return TimeBlockAnalysis(
            time_range=f"{chunk.start_time} - {chunk.end_time}",
            main_topic=f"Section ({', '.join(speakers[:2]) if speakers else 'Document'})",
            key_points=[f"Content: {sample_text}..."] if sample_text else [],
            action_items=[],
            decisions=[],
            timeline_events=[],
            graph_nodes=[],
            graph_edges=[],
            extra_data={'scenario': scenario}
        )

    def analyze_chunks(self, chunks: List[ChunkData], scenario: str = "meeting", source_type: str = "upload") -> List[TimeBlockAnalysis]:
        """Analyze multiple chunks with scenario-specific prompts"""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        logger.info(f"🚀 Processing {len(chunks)} chunks with 4 workers. Scenario={scenario}")
        results = [None] * len(chunks)
        
        with ThreadPoolExecutor(max_workers=4) as executor:
            future_to_chunk = {
                executor.submit(self._analyze_with_retry, chunk, scenario, source_type): i 
                for i, chunk in enumerate(chunks)
            }
            
            for future in as_completed(future_to_chunk):
                chunk_index = future_to_chunk[future]
                try:
                    results[chunk_index] = future.result()
                except Exception as e:
                    logger.error(f"❌ Failed to analyze chunk {chunk_index + 1}: {e}")
                    results[chunk_index] = self._create_fallback_analysis(chunks[chunk_index], scenario)
        
        logger.info("✅ All chunks analyzed successfully")
        return results
    
    def _analyze_with_retry(self, chunk: ChunkData, scenario: str, source_type: str) -> TimeBlockAnalysis:
        """Analyze chunk with retry logic"""
        import time
        
        retries = self.max_retries
        for attempt in range(retries):
            try:
                return self.analyze_chunk(chunk, scenario, source_type)
            except Exception as e:
                if attempt == retries - 1:
                    raise
                logger.warning(f"⚠️ Chunk {chunk.chunk_id} attempt {attempt + 1} failed, retrying...")
                time.sleep(1)
