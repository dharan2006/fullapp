# Methodology Flow Extraction Prompt

METHODOLOGY_EXTRACTION_PROMPT = """You are an expert at extracting research methodology from academic papers.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract the research methodology as a flowchart structure.

OUTPUT FORMAT (strict JSON only):
{{
  "methodology": {{
    "title": "Research Methodology",
    "type": "experimental",
    "steps": [
      {{
        "id": "step1",
        "name": "Data Collection",
        "description": "Survey of 500 participants",
        "inputs": ["Research questions", "Sample criteria"],
        "outputs": ["Raw survey data"],
        "methods": ["Online survey", "Random sampling"],
        "duration": "2 weeks",
        "order": 1
      }},
      {{
        "id": "step2",
        "name": "Data Analysis",
        "description": "Statistical analysis using SPSS",
        "inputs": ["Raw survey data"],
        "outputs": ["Statistical results"],
        "methods": ["Regression analysis", "T-test"],
        "duration": "1 week",
        "order": 2,
        "depends_on": ["step1"]
      }}
    ]
  }},
  "metadata": {{
    "total_steps": 5,
    "methodology_type": "quantitative",
    "tools_used": ["SPSS", "Python"]
  }}
}}

RULES:
1. Extract methodology steps in order
2. Identify inputs and outputs for each step
3. Note methods/tools used
4. Show dependencies between steps
5. Classify methodology type (quantitative, qualitative, mixed)
6. Return strictly valid JSON

OUTPUT:"""
