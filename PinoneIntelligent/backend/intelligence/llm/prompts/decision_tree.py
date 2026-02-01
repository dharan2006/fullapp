# Decision Tree Extraction Prompt

DECISION_TREE_EXTRACTION_PROMPT = """You are an expert at extracting decisions and their alternatives from discussions.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract all decisions made, alternatives considered, and outcomes discussed.

OUTPUT FORMAT (strict JSON only):
{{
  "decisions": [
    {{
      "id": "decision1",
      "question": "Which database to use?",
      "chosen_option": "PostgreSQL",
      "alternatives": [
        {{
          "option": "MongoDB",
          "pros": ["Flexible schema", "Easy scaling"],
          "cons": ["Less ACID compliance", "Complex joins"]
        }},
        {{
          "option": "PostgreSQL",
          "pros": ["ACID compliant", "Strong consistency"],
          "cons": ["Vertical scaling limits"]
        }}
      ],
      "rationale": "Chose PostgreSQL for data consistency requirements",
      "decided_by": "Team consensus",
      "impact": "high"
    }}
  ],
  "metadata": {{
    "total_decisions": 4,
    "pending_decisions": 1
  }}
}}

RULES:
1. Identify all decision points discussed
2. List all alternatives/options considered
3. Extract pros/cons where discussed
4. Note the final decision and rationale
5. Mark impact level: high, medium, low
6. Return strictly valid JSON

OUTPUT:"""
