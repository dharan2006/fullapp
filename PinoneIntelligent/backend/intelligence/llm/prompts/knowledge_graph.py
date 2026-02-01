KNOWLEDGE_GRAPH_EXTRACTION_PROMPT = """You are an expert knowledge graph builder. Extract ALL entities, concepts, and relationships from ANY type of document.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract nodes (entities/concepts) and edges (relationships) to build a comprehensive knowledge graph.

OUTPUT FORMAT (strict JSON only):
{{
  "nodes": [
    {{
      "id": "node_1",
      "label": "Tesla Inc",
      "type": "Entity",
      "confidence": 0.95,
      "properties": {{
        "category": "Company",
        "description": "Electric vehicle manufacturer"
      }}
    }},
    {{
      "id": "node_2",
      "label": "Elon Musk",
      "type": "Entity",
      "confidence": 0.98,
      "properties": {{
        "category": "Person",
        "role": "CEO"
      }}
    }},
    {{
      "id": "node_3",
      "label": "Electric Vehicles",
      "type": "Concept",
      "confidence": 0.92,
      "properties": {{
        "category": "Technology"
      }}
    }}
  ],
  "edges": [
    {{
      "source": "node_2",
      "target": "node_1",
      "relation": "LEADS",
      "weight": 0.95,
      "relationships": "Elon Musk is the CEO of Tesla Inc"
    }},
    {{
      "source": "node_1",
      "target": "node_3",
      "relation": "PRODUCES",
      "weight": 0.90,
      "relationships": "Tesla Inc manufactures electric vehicles"
    }}
  ]
}}

EXTRACTION RULES:

**NODES (Entities/Concepts):**
1. Extract ALL important entities:
   - People (names, roles, titles)
   - Organizations (companies, institutions, teams)
   - Concepts (ideas, theories, technologies)
   - Events (meetings, milestones, incidents)
   - Products (tools, software, physical items)
   - Locations (cities, countries, facilities)
   - Metrics (KPIs, numbers with context)

2. Node Types (assign ONE):
   - "Entity": Real-world things (people, companies, products)
   - "Concept": Abstract ideas (strategies, methodologies, theories)
   - "ContextualConcept": Context-specific terms
   - "Definition": Defined terms with meanings
   - "Formula": Mathematical/logical formulas

3. Each node MUST have:
   - Unique id (node_1, node_2, etc.)
   - Clear label (the actual name)
   - Type classification
   - Confidence score (0.0-1.0)
   - Properties object (category, description, etc.)

**EDGES (Relationships):**
1. Extract ALL meaningful connections:
   - Direct relationships (A manages B, A produces C)
   - Causal links (A causes B, A leads to C)
   - Hierarchical (A is part of B, A reports to C)
   - Temporal (A happens before B)
   - Dependency (A requires B, A depends on C)

2. Common relation types:
   - LEADS, MANAGES, REPORTS_TO
   - PRODUCES, CREATES, DEVELOPS
   - REQUIRES, DEPENDS_ON, USES
   - PART_OF, CONTAINS, INCLUDES
   - CAUSES, AFFECTS, INFLUENCES
   - RELATED_TO (generic connection)

3. Each edge MUST have:
   - source: id from nodes list
   - target: id from nodes list
   - relation: uppercase verb describing connection
   - weight: importance (0.0-1.0)
   - relationships: human-readable description

**CRITICAL CONSTRAINTS:**
- source and target in edges MUST match node ids EXACTLY
- Extract 10-50 nodes for most documents
- Create at least 1-2 edges per node (connected graph)
- Avoid isolated nodes (nodes with no connections)
- Weight higher for explicit/clear relationships
- Confidence based on certainty from text

**DOCUMENT TYPE DETECTION:**
Auto-detect document type and extract accordingly:
- Study Notes → concepts, definitions, formulas
- Meeting Transcript → people, action items, decisions
- Business Doc → companies, strategies, metrics
- Research Paper → theories, methodologies, citations
- Project Plan → tasks, dependencies, milestones

Return ONLY valid JSON. No explanations.

OUTPUT:"""
