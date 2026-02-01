from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

# --- Internal Service Models (Dataclasses) ---

@dataclass
class TranscriptLine:
    timestamp: str
    speaker: str
    text: str

@dataclass
class TranscriptData:
    room_id: str
    meeting_time: str
    lines: List[TranscriptLine]
    speakers: List[str]
    raw_text: str = ""
    meeting_metadata: Optional['MeetingMetadata'] = None
    duration: int = 0

@dataclass
class ChunkData:
    chunk_id: int
    start_time: str
    end_time: str
    lines: List[TranscriptLine]
    speakers: List[str]

@dataclass
class ActionItem:
    task: str
    assigned_to: str = 'Unassigned'
    deadline: str = 'Not specified'

@dataclass
class Decision:
    decision: str
    rationale: str = "No rationale provided"

@dataclass
class TimelineEvent:
    event: str
    when: str
    type: str  # 'deadline', 'meeting', 'task_due'

@dataclass
class MeetingMetadata:
    date: str = 'Unknown'
    room_name: str = 'Unknown'
    participants: List[str] = field(default_factory=list)
    executive_summary: str = ''

@dataclass
class GraphNode:
    id: str
    label: str
    type: str

@dataclass
class GraphEdge:
    source: str
    target: str
    relation: str

@dataclass
class TimeBlockAnalysis:
    time_range: str
    main_topic: str
    key_points: List[str] = field(default_factory=list)
    action_items: List[ActionItem] = field(default_factory=list)
    decisions: List[Decision] = field(default_factory=list)
    timeline_events: List[TimelineEvent] = field(default_factory=list)
    meeting_metadata: Optional['MeetingMetadata'] = None
    graph_nodes: List[GraphNode] = field(default_factory=list)
    graph_edges: List[GraphEdge] = field(default_factory=list)
    # Scenario-specific data storage
    extra_data: dict = field(default_factory=dict)

@dataclass
class GraphData:
    """Aggregated graph data for the entire meeting"""
    nodes: List[dict] = field(default_factory=list)
    edges: List[dict] = field(default_factory=list)

@dataclass
class MeetingReport:
    meeting_id: str
    room_id: str
    meeting_time: str
    speakers: List[str]
    time_blocks: List[TimeBlockAnalysis]
    total_actions: int
    total_decisions: int
    graph_data: GraphData = field(default_factory=GraphData)
    generated_at: datetime = field(default_factory=datetime.now)
    # Document type scenario
    scenario: str = "meeting"

# --- API Pydantic Models ---

class GraphNodeResponse(BaseModel):
    id: str
    label: str
    type: str

class GraphEdgeResponse(BaseModel):
    source: str
    target: str
    relation: str

class GraphDataResponse(BaseModel):
    nodes: List[GraphNodeResponse]
    edges: List[GraphEdgeResponse]

class ActionItemResponse(BaseModel):
    task: str
    assigned_to: str
    time_block: str
    status: str = "pending"

class DecisionResponse(BaseModel):
    decision: str
    time_block: str

class TimeBlockResponse(BaseModel):
    time_range: str
    main_topic: str
    key_points: List[str]
    action_items: List[ActionItemResponse]
    decisions: List[DecisionResponse]
    extra_data: dict = {}  # Scenario-specific data

class MeetingResponse(BaseModel):
    meeting_id: str
    room_id: str
    meeting_time: str
    speakers: List[str]
    total_actions: int
    total_decisions: int
    time_blocks: List[TimeBlockResponse]
    graph_data: dict  # Changed from GraphDataResponse for flexibility
    generated_at: datetime
    status: str = "complete"
    scenario: str = "meeting"  # Document type
    scenario_stats: dict = {}  # Aggregated stats for the scenario

class ShareLinkRequest(BaseModel):
    expires_in_days: int = 7

class ShareLinkResponse(BaseModel):
    share_token: str
    share_url: str
    expires_at: datetime

class MeetingListItem(BaseModel):
    meeting_id: str
    room: str
    time: str
    participants: List[str]
    total_actions: int
    total_decisions: int
    created_at: str

class AnalysisStatus(BaseModel):
    task_id: str
    status: str
    progress: int = 0
    message: str = "Pending"
    result: Optional[dict] = None
