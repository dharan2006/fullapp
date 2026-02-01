STUDY_NOTES_EXTRACTION_PROMPT = """You are an expert educational content analyzer. Extract structured information from study notes.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract ALL concepts, definitions, formulas, and relationships found in the text.
For each entity, provide a confidence score (0.0 to 1.0) indicating how certain you are.

OUTPUT FORMAT (strict JSON only):
{{
  "concepts": [
    {{
      "name": "Photosynthesis",
      "definition": "Process by which plants convert light into chemical energy",
      "category": "Biology",
      "importance": "high",
      "confidence": 0.95,
      "source_span": "Photosynthesis is the process..."
    }}
  ],
  "definitions": [
    {{
      "term": "Chlorophyll",
      "meaning": "Green pigment in plants",
      "confidence": 0.92
    }}
  ],
  "formulas": [
    {{
      "name": "Photosynthesis Equation",
      "formula": "6CO2 + 6H2O + light \u2192 C6H12O6 + 6O2",
      "usage": "Shows inputs and outputs of photosynthesis",
      "confidence": 0.98
    }}
  ],
  "relationships": [
    {{
      "source": "Photosynthesis",
      "target": "Chlorophyll",
      "type": "requires",
      "description": "Photosynthesis requires chlorophyll to capture light",
      "confidence": 0.93
    }}
  ]
}}

CRITICAL RULES:
1. Extract ONLY information explicitly stated in the text
2. ACTIVELY LOOK FOR RELATIONSHIPS between concepts (e.g. "requires", "leads to", "part of").
3. IMPORTANT: "source" and "target" in relationships MUST EXACTLY MATCH the "name" of a concept found in the "concepts" list. Do not create relationships for concepts you haven't defined.
4. Assign confidence based on clarity and completeness of information.
5. Use source_span to show exact text where you found the entity.
6. If a section has no data, use empty array [].
7. Return strictly valid JSON.

OUTPUT:"""
