# Citations Network Extraction Prompt

CITATIONS_EXTRACTION_PROMPT = """You are an expert at extracting citations and references from research papers.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract all citations, references, and their relationships to form a citation network.

OUTPUT FORMAT (strict JSON only):
{{
  "main_paper": {{
    "id": "main",
    "title": "Current Paper Title",
    "authors": ["Author1", "Author2"],
    "year": 2024
  }},
  "citations": [
    {{
      "id": "cite1",
      "title": "Referenced Paper Title",
      "authors": ["Other Author"],
      "year": 2020,
      "citation_context": "As demonstrated by [1], neural networks...",
      "citation_type": "supporting",
      "section": "Introduction",
      "frequency": 3
    }}
  ],
  "relationships": [
    {{
      "source": "main",
      "target": "cite1",
      "type": "cites",
      "context": "builds upon"
    }}
  ],
  "metadata": {{
    "total_citations": 25,
    "citation_types": {{"supporting": 15, "contrasting": 5, "methodological": 5}}
  }}
}}

RULES:
1. Extract all referenced works
2. Identify citation context (supporting, contrasting, methodological)
3. Note which sections cite which papers
4. Extract author names and years when available
5. Count citation frequency
6. Return strictly valid JSON

OUTPUT:"""
