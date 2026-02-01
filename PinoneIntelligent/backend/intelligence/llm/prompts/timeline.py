# Timeline Extraction Prompt

TIMELINE_EXTRACTION_PROMPT = """You are an expert at extracting timeline events from meeting transcripts and discussions.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract all events, discussions, and timestamps to create a chronological timeline.

OUTPUT FORMAT (strict JSON only):
{{
  "events": [
    {{
      "id": "event1",
      "timestamp": "00:05:30",
      "time_label": "5 mins",
      "title": "Project Status Update",
      "description": "Team discussed current sprint progress",
      "speaker": "John",
      "type": "discussion",
      "importance": "high",
      "tags": ["status", "sprint"]
    }}
  ],
  "participants": ["John", "Sarah", "Mike"],
  "total_duration": "45:00",
  "metadata": {{
    "total_events": 12,
    "event_types": {{"discussion": 5, "decision": 3, "action": 4}}
  }}
}}

RULES:
1. Extract all significant discussion points
2. Infer timestamps if not explicit (use relative positions)
3. Identify speakers when mentioned
4. Classify event types: discussion, decision, action, question
5. Mark importance: high, medium, low
6. Return strictly valid JSON

OUTPUT:"""
