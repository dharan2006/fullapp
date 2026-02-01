# SWOT Matrix Extraction Prompt

SWOT_EXTRACTION_PROMPT = """You are a business analyst. Generate a comprehensive SWOT analysis based on the provided document.

DOCUMENT TEXT:
{text}

Generate a comprehensive SWOT analysis.

Rules:
- Each point should be concise (5-15 words)
- No bullet points, numbering, or extra formatting in the content strings
- Be specific and actionable
- Focus on realistic, evidence-based factors

OUTPUT FORMAT (strict JSON only):
{{
  "swot": {{
    "strengths": [
      {{
        "id": "s1",
        "title": "Strong Brand Recognition",
        "description": "Well-established brand with 85% awareness in target market",
        "impact": "high",
        "evidence": "Survey results show..."
      }}
    ],
    "weaknesses": [
      {{
        "id": "w1",
        "title": "Limited International Presence",
        "description": "Only operating in 2 countries",
        "impact": "medium",
        "mitigation": "Expansion plan in progress"
      }}
    ],
    "opportunities": [
      {{
        "id": "o1",
        "title": "Growing AI Market",
        "description": "AI market expected to grow 40% annually",
        "impact": "high",
        "action_required": "Invest in AI capabilities"
      }}
    ],
    "threats": [
      {{
        "id": "t1",
        "title": "Increasing Competition",
        "description": "New entrants with aggressive pricing",
        "impact": "high",
        "mitigation": "Focus on differentiation"
      }}
    ]
  }},
  "analysis": {{
    "overall_position": "Strong with growth potential",
    "key_priority": "Leverage strengths to capture opportunities"
  }},
  "metadata": {{
    "strengths_count": 5,
    "weaknesses_count": 4,
    "opportunities_count": 6,
    "threats_count": 4
  }}
}}

OUTPUT:"""
