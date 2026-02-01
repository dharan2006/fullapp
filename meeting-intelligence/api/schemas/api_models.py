from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# --- Request Models ---

class TranscriptUpload(BaseModel):
    content: str = Field(..., description="Raw transcript text")
    room_id: Optional[str] = "Conference Room"
    meeting_time: Optional[str] = None

class ShareLinkRequest(BaseModel):
    meeting_id: str
    expires_in_days: int = 7

class WebhookTranscript(BaseModel):
    meeting_title: str
    meeting_time: str
    participants: List[str]
    transcript: str

# --- Response Models ---

class ActionItemResponse(BaseModel):
    task: str
    assigned_to: str
    time_block: str

class DecisionResponse(BaseModel):
    decision: str
    time_block: str

class TimeBlockResponse(BaseModel):
    time_range: str
    main_topic: str
    key_points: List[str]
    action_items: List[ActionItemResponse]
    decisions: List[DecisionResponse]

class MeetingResponse(BaseModel):
    meeting_id: str
    room_id: str
    meeting_time: str
    speakers: List[str]
    total_actions: int
    total_decisions: int
    time_blocks: List[TimeBlockResponse]
    generated_at: datetime

class AnalysisStatus(BaseModel):
    task_id: str
    status: str
    progress: int
    meeting_id: Optional[str] = None
    message: Optional[str] = None

class ShareLinkResponse(BaseModel):
    share_token: str
    share_url: str
    expires_at: datetime
