"""
Document Upload Routes - Handles generic document uploads
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from typing import Optional
from sqlalchemy.orm import Session
import tempfile
import os

from core.types import ScenarioType, SourceType
from core.models import UniversalDocument, DocumentMetadata
from services.processors.factory import ProcessorFactory, DocumentRouter
from services.llm.llm_service import LLMService
from utils.logger import setup_logger
from database.connection import get_db
from database.repository import DocumentRepository
from core.types import ProcessingStatus

# Register processors
import services.processors.meeting
import services.processors.study_notes
import services.processors.project_plan
import services.processors.business_doc
import services.processors.research_paper

router = APIRouter()
logger = setup_logger(__name__)
llm_service = LLMService()

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    scenario: ScenarioType = Form(...),
    db: Session = Depends(get_db)
):
    """Upload document + Select Scenario -> Analyze"""
    logger.info(f"📤 Upload: {file.filename} Scenario: {scenario.value}")
    
    # Extract text properly (handling .docx, .pdf, binaries)
    from services.extractors.text_extractor import extract_text_from_file
    text = await extract_text_from_file(file)
    
    # Create Document Object
    doc = UniversalDocument(
        source_type=SourceType.UPLOAD,
        scenario=scenario,
        raw_text=text,
        metadata=DocumentMetadata(title=file.filename)
    )
    
    # Db Repository
    repo = DocumentRepository(db)
    repo.create_document(doc)
    
    try:
        # Route to Processor
        repo.update_status(doc.id, ProcessingStatus.ANALYZING)
        processor = DocumentRouter.route(doc, llm_service)
        
        # Analyze
        result = processor.analyze(doc)
        
        # Save Result
        repo.save_analysis(result)
        
        return {
            "status": "completed",
            "document_id": doc.id,
            "scenario": scenario.value,
            "summary": result.summary,
            "graph": result.graph.to_dict()
        }
    except Exception as e:
        logger.error(f"❌ Analysis failed: {e}", exc_info=True)
        repo.update_status(doc.id, ProcessingStatus.FAILED)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{document_id}")
async def get_document(document_id: str, db: Session = Depends(get_db)):
    """Get document analysis result"""
    from database.models import Document, DocumentAnalysis
    
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    analysis = db.query(DocumentAnalysis).filter(DocumentAnalysis.document_id == document_id).first()
    
    # Transform new graph format to old time_blocks format for frontend compatibility
    time_blocks = []
    scenario_stats = {
        'total_concepts': 0,
        'total_definitions': 0,
        'total_examples': 0,
        'total_formulas': 0,
        'total_milestones': 0,
        'total_tasks': 0,
        'total_risks': 0,
        'total_hypotheses': 0,
        'total_findings': 0,
        'total_objectives': 0,
        'total_strategies': 0,
        'total_recommendations': 0
    }
    
    if analysis and analysis.structured_data:
        data = analysis.structured_data
        
        # Build extra_data for scenario-specific content
        extra_data = {
            'scenario': doc.scenario,
            'concepts': data.get('concepts', []),
            'definitions': data.get('definitions', []),
            'examples': data.get('examples', []),
            'formulas': data.get('formulas', []),
            'milestones': data.get('milestones', []),
            'tasks': data.get('tasks', []),
            'dependencies': data.get('dependencies', []),
            'risks': data.get('risks', []),
            'hypotheses': data.get('hypotheses', []),
            'methodology': data.get('methodology', []),
            'findings': data.get('findings', []),
            'conclusions': data.get('conclusions', []),
            'objectives': data.get('objectives', []),
            'strategies': data.get('strategies', []),
            'metrics': data.get('metrics', []),
            'stakeholders': data.get('stakeholders', []),
            'recommendations': data.get('recommendations', [])
        }
        
        # Aggregate stats
        scenario_stats['total_concepts'] = len(extra_data['concepts'])
        scenario_stats['total_definitions'] = len(extra_data['definitions'])
        scenario_stats['total_examples'] = len(extra_data['examples'])
        scenario_stats['total_formulas'] = len(extra_data['formulas'])
        scenario_stats['total_milestones'] = len(extra_data['milestones'])
        scenario_stats['total_tasks'] = len(extra_data['tasks'])
        scenario_stats['total_risks'] = len(extra_data['risks'])
        scenario_stats['total_hypotheses'] = len(extra_data['hypotheses'])
        scenario_stats['total_findings'] = len(extra_data['findings'])
        scenario_stats['total_objectives'] = len(extra_data['objectives'])
        scenario_stats['total_strategies'] = len(extra_data['strategies'])
        scenario_stats['total_recommendations'] = len(extra_data['recommendations'])
        
        # Create a single time_block from structured data
        block = {
            "time_range": "Full Document",
            "main_topic": doc.title or "Document Analysis",
            "key_points": data.get('key_points', data.get('key_topics', [])),
            "action_items": [],
            "decisions": [],
            "extra_data": extra_data
        }
        
        # Handle meeting-style action items
        if "action_items" in data:
            for item in data.get("action_items", []):
                block["action_items"].append({
                    "task": item.get("task", ""),
                    "assigned_to": item.get("assigned_to", "Unknown")
                })
        
        # Handle decisions
        if "decisions" in data:
            for dec in data.get("decisions", []):
                block["decisions"].append({
                    "decision": dec.get("decision", ""),
                    "rationale": dec.get("rationale", "")
                })
        
        time_blocks.append(block)
    
    # Format graph_data properly
    graph_data = {"nodes": [], "edges": []}
    if analysis and analysis.graph_data:
        if isinstance(analysis.graph_data, dict):
            graph_data = {
                "nodes": analysis.graph_data.get("nodes", []),
                "edges": analysis.graph_data.get("edges", [])
            }
    
    # Calculate totals
    total_actions = sum(len(b.get('action_items', [])) for b in time_blocks)
    total_decisions = sum(len(b.get('decisions', [])) for b in time_blocks)
    
    return {
        "meeting_id": doc.id,
        "document_id": doc.id,
        "status": doc.status,
        "room_id": doc.title,
        "room": doc.title,
        "time": str(doc.created_at),
        "meeting_time": str(doc.created_at),
        "scenario": doc.scenario,
        "scenario_stats": scenario_stats,
        "speakers": [],
        "total_actions": total_actions,
        "total_decisions": total_decisions,
        "time_blocks": time_blocks,
        "graph_data": graph_data,
        "generated_at": str(doc.created_at),
        "report": {
            "room_id": doc.title,
            "meeting_time": str(doc.created_at),
            "summary": analysis.summary if analysis else "",
            "time_blocks": time_blocks,
            "graph_data": graph_data,
            "structured_data": analysis.structured_data if analysis else {}
        }
    }
