# Strategy Tree Extraction Prompt

STRATEGY_EXTRACTION_PROMPT = """You are an expert at extracting strategic goals and initiatives from business documents.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract the strategic hierarchy: vision, goals, objectives, and initiatives.

OUTPUT FORMAT (strict JSON only):
{{
  "vision": "To be the leading provider of AI solutions",
  "mission": "Empowering businesses through intelligent automation",
  "strategic_goals": [
    {{
      "id": "goal1",
      "name": "Market Expansion",
      "description": "Expand into 3 new markets by 2025",
      "category": "Growth",
      "priority": "high",
      "timeline": "2024-2025",
      "objectives": [
        {{
          "id": "obj1",
          "name": "Enter European Market",
          "target": "Launch in UK, Germany, France",
          "deadline": "Q2 2024",
          "status": "in_progress",
          "initiatives": [
            {{
              "id": "init1",
              "name": "Hire EU Sales Team",
              "owner": "HR",
              "budget": 500000
            }}
          ]
        }}
      ]
    }}
  ],
  "metadata": {{
    "total_goals": 4,
    "total_objectives": 12,
    "total_initiatives": 25
  }}
}}

RULES:
1. Extract vision and mission statements
2. Identify strategic goals (high-level)
3. Break down into objectives (measurable)
4. List initiatives (specific actions)
5. Include timelines and ownership
6. Return strictly valid JSON

OUTPUT:"""
