from enum import Enum

class ScenarioType(str, Enum):
    STUDY_NOTES = "study_notes"
    MEETING = "meeting"
    PROJECT_PLAN = "project_plan"
    RESEARCH_PAPER = "research_paper"
    BUSINESS_DOC = "business_doc"

class EntityType(str, Enum):
    CONCEPT = "Concept"
    DEFINITION = "Definition"
    FORMULA = "Formula"
    PERSON = "Person"
    TASK = "Task"
    DECISION = "Decision"
    ACTION_ITEM = "ActionItem"
    MILESTONE = "Milestone"

class RelationType(str, Enum):
    RELATES_TO = "RELATES_TO"
    DEFINES = "DEFINES"
    CONTAINS = "CONTAINS"
    ASSIGNED_TO = "ASSIGNED_TO"
    DEPENDS_ON = "DEPENDS_ON"
