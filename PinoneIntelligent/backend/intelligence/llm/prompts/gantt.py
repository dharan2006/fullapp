# Gantt Chart Extraction Prompt

GANTT_EXTRACTION_PROMPT = """You are an expert at extracting project tasks and timelines from project plans.

DOCUMENT TEXT:
{text}

YOUR TASK:
Extract all tasks, milestones, and dependencies to create a Gantt chart.

OUTPUT FORMAT (strict JSON only):
{{
  "tasks": [
    {{
      "id": "task1",
      "name": "Requirements Gathering",
      "start_date": "2024-01-15",
      "end_date": "2024-01-30",
      "duration_days": 15,
      "progress": 0,
      "dependencies": [],
      "assignee": "Business Analyst",
      "milestone": false,
      "phase": "Planning"
    }},
    {{
      "id": "milestone1",
      "name": "Requirements Signed Off",
      "start_date": "2024-01-31",
      "end_date": "2024-01-31",
      "duration_days": 0,
      "progress": 0,
      "dependencies": ["task1"],
      "milestone": true,
      "phase": "Planning"
    }}
  ],
  "phases": ["Planning", "Development", "Testing", "Deployment"],
  "project_start": "2024-01-15",
  "project_end": "2024-06-30",
  "metadata": {{
    "total_tasks": 15,
    "total_milestones": 4,
    "critical_path": ["task1", "task3", "task7"]
  }}
}}

RULES:
1. Extract all tasks with their durations
2. Infer dates if not explicit (use relative timing)
3. Identify dependencies between tasks
4. Mark milestones (zero-duration checkpoints)
5. Group tasks into phases
6. Return strictly valid JSON

OUTPUT:"""
