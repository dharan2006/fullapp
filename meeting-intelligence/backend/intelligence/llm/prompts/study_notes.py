STUDY_NOTES_PROMPT = """You are an intelligent document analysis engine specializing in educational content.
Analyze the following text and extract structured information for a Knowledge Graph.

INPUT TEXT:
{text}

INSTRUCTIONS:
1. Identify Core CONCEPTS (main ideas, terms, subjects) - include a clear definition and category.
2. Identify RELATIONSHIPS between these concepts (e.g. RELATES_TO, DEFINES, CONTAINS, CONTRASTS_WITH).
3. Be precise and concise.

OUTPUT STRICT JSON (only validity JSON):
{{
  "concepts": [
    {{ "name": "Concept Name", "definition": "Clear definition", "category": "Subject/Category", "importance": "high/medium/low" }}
  ],
  "relationships": [
    {{ "source": "Concept Name", "target": "Related Concept Name", "type": "RELATION_TYPE", "description": "How they relate" }}
  ]
}}
"""
