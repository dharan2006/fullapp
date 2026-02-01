"""
Webhook Routes - Auto-process meeting transcripts
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session

from core.types import ScenarioType, SourceType, ProcessingStatus
from core.models import UniversalDocument, DocumentMetadata
from services.processors.factory import ProcessorFactory, DocumentRouter
from services.llm.llm_service import LLMService
from database.connection import get_db
from database.repository import DocumentRepository
from utils.logger import setup_logger

# Import processors to ensure registration
import services.processors.meeting

router = APIRouter()
logger = setup_logger(__name__)
llm_service = LLMService()

from api.schemas.api_models import WebhookTranscript

@router.post("/transcript")
async def receive_transcript(
    payload: WebhookTranscript,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Receive meeting transcript via webhook -> Auto-process as MEETING"""
    logger.info(f"📞 Webhook received: {payload.meeting_title}")
    
    # 1. Create Document
    doc = UniversalDocument(
        source_type=SourceType.WEBHOOK,
        scenario=ScenarioType.MEETING, # Force Scenario
        raw_text=payload.transcript,
        metadata=DocumentMetadata(
            title=payload.meeting_title,
            date=payload.meeting_time,
            participants=payload.participants
        )
    )
    
    # 2. Persist Initial Document
    repo = DocumentRepository(db)
    repo.create_document(doc)
    
    # 3. Add to Background Task
    background_tasks.add_task(process_background, doc)
    
    return {"status": "processing", "meeting_id": doc.id}

async def process_background(doc: UniversalDocument):
    from database.connection import SessionLocal
    db = SessionLocal()
    repo = DocumentRepository(db)
    
    try:
        logger.info(f"🚀 Processing meeting: {doc.id}")
        
        # Update status
        repo.update_status(doc.id, ProcessingStatus.ANALYZING)
        
        processor = DocumentRouter.route(doc, llm_service)
        result = processor.analyze(doc)
        
        logger.info(f"✅ Meeting processed: {len(result.graph.nodes)} nodes created")
        
        # Store result in DB
        repo.save_analysis(result)
        
    except Exception as e:
        logger.error(f"❌ Processing failed: {e}", exc_info=True)
        repo.update_status(doc.id, ProcessingStatus.FAILED)
    finally:
        db.close()
