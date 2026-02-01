# Hierarchy Extraction Prompt

HIERARCHY_EXTRACTION_PROMPT = """You are an expert at extracting organizational hierarchies from documents.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract the hierarchical structure (org chart, team structure, or topic hierarchy).

OUTPUT FORMAT (strict JSON only):
{{
  "root": {{
    "id": "root",
    "name": "CEO / John Smith",
    "role": "Chief Executive Officer",
    "children": [
      {{
        "id": "cto",
        "name": "Sarah Johnson",
        "role": "Chief Technology Officer",
        "department": "Engineering",
        "children": [
          {{
            "id": "eng_lead",
            "name": "Mike Chen",
            "role": "Engineering Lead",
            "team_size": 5,
            "children": []
          }}
        ]
      }}
    ]
  }},
  "type": "organizational",
  "metadata": {{
    "total_nodes": 12,
    "max_depth": 4,
    "departments": ["Engineering", "Product", "Sales"]
  }}
}}

RULES:
1. Identify the root/top level entity
2. Extract parent-child relationships
3. Include roles/titles when available
4. Handle both organizational and topical hierarchies
5. Maximum depth of 5 levels
6. Return strictly valid JSON

OUTPUT:"""
