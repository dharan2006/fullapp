# Flashcards Extraction Prompt

FLASHCARDS_EXTRACTION_PROMPT = """You are an expert educator creating study flashcards from educational content.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract key concepts and create question-answer flashcards for effective learning.

OUTPUT FORMAT (strict JSON only):
{{
  "flashcards": [
    {{
      "id": "card1",
      "question": "What is photosynthesis?",
      "answer": "The process by which plants convert light energy into chemical energy stored in glucose.",
      "category": "Biology",
      "difficulty": "medium",
      "tags": ["plants", "energy", "process"],
      "hint": "Think about how plants make food"
    }}
  ],
  "metadata": {{
    "total_cards": 10,
    "categories": ["Biology", "Chemistry"],
    "difficulty_distribution": {{"easy": 3, "medium": 5, "hard": 2}}
  }}
}}

RULES:
1. Create clear, focused questions
2. Answers should be concise but complete
3. Difficulty: easy (definitions), medium (explanations), hard (applications)
4. Include helpful hints for harder questions
5. Group by category when possible
6. Create 5-20 flashcards depending on content length
7. Return strictly valid JSON

OUTPUT:"""
