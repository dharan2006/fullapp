# Action Items Extraction Prompt

ACTION_ITEMS_EXTRACTION_PROMPT = """You are an expert at extracting action items from meeting transcripts.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract all action items, tasks, and to-dos with their owners, deadlines, and dependencies.

OUTPUT FORMAT (strict JSON only):
{{
  "action_items": [
    {{
      "id": "action1",
      "title": "Complete API documentation",
      "description": "Document all REST endpoints with examples",
      "owner": "John",
      "deadline": "2024-02-15",
      "priority": "high",
      "status": "pending",
      "dependencies": ["action2"],
      "category": "Documentation",
      "mentioned_by": "Sarah"
    }}
  ],
  "summary": {{
    "total_items": 8,
    "by_priority": {{"high": 3, "medium": 4, "low": 1}},
    "by_owner": {{"John": 3, "Sarah": 2, "Unassigned": 3}}
  }}
}}

RULES:
1. Extract ALL mentioned tasks, to-dos, and action items
2. Identify ownership (who is responsible)
3. Extract or infer deadlines where possible
4. Identify dependencies between items
5. Assign priority based on context (urgency words like "ASAP", "critical")
6. Return strictly valid JSON

OUTPUT:"""
