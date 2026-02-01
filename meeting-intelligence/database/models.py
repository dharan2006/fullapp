from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .connection import Base
from core.types import SourceType, ScenarioType, ProcessingStatus

def generate_uuid():
    return str(uuid.uuid4())

# --- Legacy / Specific Models ---

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(String, primary_key=True, default=generate_uuid)
    meeting_name = Column(String, index=True) 
    room_id = Column(String)
    meeting_time = Column(String) 
    participants = Column(String, nullable=True)
    duration = Column(Integer, nullable=True)
    status = Column(String, default="processing")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    security = relationship("Security", back_populates="meeting", uselist=False, cascade="all, delete-orphan")
    analysis = relationship("Analysis", back_populates="meeting", uselist=False, cascade="all, delete-orphan")

class Security(Base):
    __tablename__ = "security"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(String, ForeignKey("meetings.id"), unique=True)
    share_token = Column(String, index=True)
    expires_at = Column(DateTime)
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    meeting = relationship("Meeting", back_populates="security")

class Analysis(Base):
    __tablename__ = "analysis"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(String, ForeignKey("meetings.id"), unique=True)
    report_content = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    meeting = relationship("Meeting", back_populates="analysis")

# --- Universal Document Models ---

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=generate_uuid)
    source_type = Column(String) # Enum: SourceType
    scenario = Column(String)    # Enum: ScenarioType
    title = Column(String)
    raw_text = Column(Text)      
    meta_data = Column(JSON)     # Additional metadata (dict)
    status = Column(String, default=ProcessingStatus.PENDING.value)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    analysis = relationship("DocumentAnalysis", back_populates="document", uselist=False, cascade="all, delete-orphan")

class DocumentAnalysis(Base):
    __tablename__ = "document_analysis"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    document_id = Column(String, ForeignKey("documents.id"), unique=True)
    
    summary = Column(Text)
    structured_data = Column(JSON)
    graph_data = Column(JSON) # Stores the Graph object as Dict
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    document = relationship("Document", back_populates="analysis")
