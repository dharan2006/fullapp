"""
Core Enumerations for Pi One Intelligence Platform
"""
from enum import Enum

class SourceType(str, Enum):
    """Where the document came from"""
    WEBHOOK = "webhook"      # Real-time meeting transcript
    UPLOAD = "upload"        # User-uploaded file
    API = "api"             # API submission

class ScenarioType(str, Enum):
    """Type of document being analyzed"""
    MEETING = "meeting"
    STUDY_NOTES = "study_notes"
    PROJECT_PLAN = "project_plan"
    RESEARCH_PAPER = "research_paper"
    BUSINESS_DOC = "business_document"
    TECHNICAL_DOC = "technical_document"
    BRAINSTORM = "brainstorming_session"
    INTERVIEW = "interview"

class ProcessingStatus(str, Enum):
    """Document processing status"""
    PENDING = "pending"
    PARSING = "parsing"
    ANALYZING = "analyzing"
    GENERATING_GRAPH = "generating_graph"
    EXPORTING = "exporting"
    COMPLETED = "completed"
    FAILED = "failed"

class NodeType(str, Enum):
    """Knowledge graph node types"""
    # Common
    TOPIC = "topic"
    METADATA = "metadata"
    
    # Meeting
    PERSON = "person"
    TASK = "task"
    DECISION = "decision"
    ACTION = "action"
    
    # Study
    CONCEPT = "concept"
    DEFINITION = "definition"
    EXAMPLE = "example"
    
    # Project
    MILESTONE = "milestone"
    RESOURCE = "resource"
    DEPENDENCY = "dependency"
    RISK = "risk"
    
    # Research
    HYPOTHESIS = "hypothesis"
    METHOD = "method"
    EVIDENCE = "evidence"
    FINDING = "finding"
    
    # Business
    OBJECTIVE = "objective"
    STRATEGY = "strategy"
    STAKEHOLDER = "stakeholder"

class EdgeType(str, Enum):
    """Knowledge graph edge/relationship types"""
    # Common
    RELATES_TO = "relates_to"
    PART_OF = "part_of"
    
    # Meeting
    ASSIGNED_TO = "assigned_to"
    DECIDED = "decided"
    DISCUSSED = "discussed"
    
    # Study
    DEFINES = "defines"
    EXEMPLIFIES = "exemplifies"
    
    # Project
    BLOCKS = "blocks"
    DEPENDS_ON = "depends_on"
    ENABLES = "enables"
    
    # Research
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    CITES = "cites"
    
    # Business
    ACHIEVES = "achieves"
    MEASURES = "measures"
