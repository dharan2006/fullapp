# Mind Map Extraction Prompt

MINDMAP_EXTRACTION_PROMPT = """You are an expert at creating structured mind maps from educational content.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract a hierarchical mind map structure from the text. Identify the main topic and all subtopics, concepts, and details organized in a tree structure.

OUTPUT FORMAT (strict JSON only):
{{
  "root": {{
    "id": "root",
    "label": "Main Topic",
    "children": [
      {{
        "id": "branch1",
        "label": "Subtopic 1",
        "color": "#6366F1",
        "children": [
          {{
            "id": "leaf1",
            "label": "Detail 1",
            "description": "Brief explanation",
            "children": []
          }}
        ]
      }}
    ]
  }},
  "metadata": {{
    "total_nodes": 10,
    "max_depth": 3,
    "main_branches": 4
  }}
}}

RULES:
1. Root should be the main topic/subject of the document
2. First-level children are main categories/themes
3. Deeper levels contain increasingly specific details
4. Use descriptive, concise labels (2-5 words)
5. Maximum depth of 4 levels
6. Include relevant colors for visual distinction
7. Return strictly valid JSON

OUTPUT:"""
