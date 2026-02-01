from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from database.repositories.document_repo import DocumentRepository
from utils.text_parser import extract_text_from_file
from orchestration.pipeline import AnalysisPipeline
from intelligence.llm.client import LLMClient
import uuid
import logging
import json
from typing import Optional, List

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize clients (MongoDB-based now)
llm_client = LLMClient()
doc_repo = DocumentRepository()
pipeline = AnalysisPipeline(llm_client, doc_repo)

# Available visualization types (simplified - no category restriction)
ALL_VISUALIZATIONS = [
    "knowledge_graph",
    "mindmap",
    "flashcards",
    "timeline",
    "action_items",
    "gantt",
    "swot"
]

@router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    selected_visualizations: str = Form("[]")  # JSON array of visualization types
):
    """
    Upload document and start analysis
    
    Args:
        file: Document file (PDF, TXT, DOCX)
        selected_visualizations: JSON array of visualization types to generate
    """
    logger.info(f"Upload received: {file.filename}")
    
    # Parse selected visualizations
    try:
        viz_list = json.loads(selected_visualizations) if selected_visualizations else []
    except json.JSONDecodeError:
        viz_list = []
    
    # Validate visualizations
    valid_viz = [v for v in viz_list if v in ALL_VISUALIZATIONS]
    
    # Check if knowledge_graph is selected
    build_kg = "knowledge_graph" in valid_viz
    
    logger.info(f"Selected visualizations: {valid_viz}")
    
    try:
        # Extract text
        raw_text = await extract_text_from_file(file)
        
        if not raw_text or len(raw_text.strip()) < 50:
            raise HTTPException(status_code=400, detail="Document is empty or too short")
        
        # Create document in MongoDB
        document_id = str(uuid.uuid4())
        
        doc = doc_repo.create_document(
            document_id=document_id,
            filename=file.filename,
            scenario="general",  # Simplified - no category
            raw_text=raw_text,
            selected_visualizations=valid_viz
        )
        
        # Start analysis in background
        background_tasks.add_task(
            pipeline.analyze_document, 
            document_id,
            build_kg,  # Build knowledge graph only if selected
            valid_viz
        )
        
        return JSONResponse(
            status_code=202,
            content={
                "message": "Document uploaded successfully. Analysis started.",
                "document_id": document_id,
                "share_id": doc.get("share_id"),
                "share_url": f"/share/{doc.get('share_id')}",
                "status": "pending",
                "selected_visualizations": valid_viz
            }
        )
        
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/{document_id}")
async def get_document(document_id: str):
    """Get document analysis results"""
    try:
        doc = doc_repo.get_document(document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get graph data
        graph_data = doc.get('graph_data', {"nodes": [], "edges": []})
        visualization_data = doc.get('visualization_data', {})
        
        return {
            "document_id": document_id,
            "share_id": doc.get('share_id'),
            "filename": doc['filename'],
            "scenario": doc.get('scenario', 'general'),
            "status": doc['status'],
            "created_at": str(doc.get('created_at', '')),
            "extraction_status": doc.get('extraction_status', {}),
            "graph_stats": doc.get('graph_stats', {}),
            "graph_data": graph_data,
            "visualization_data": visualization_data,
            "selected_visualizations": doc.get('selected_visualizations', [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/share/{share_id}")
async def get_shared_document(share_id: str):
    """Get document by shareable link ID (public access)"""
    try:
        doc = doc_repo.get_document_by_share_id(share_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Shared document not found")
        
        # Return public data (no raw_text for security)
        return {
            "share_id": share_id,
            "filename": doc['filename'],
            "status": doc['status'],
            "created_at": str(doc.get('created_at', '')),
            "graph_data": doc.get('graph_data', {"nodes": [], "edges": []}),
            "visualization_data": doc.get('visualization_data', {}),
            "selected_visualizations": doc.get('selected_visualizations', [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get shared document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/export/{document_id}")
async def export_document(document_id: str):
    """Export full document data as JSON"""
    try:
        doc = doc_repo.export_document(document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return JSONResponse(
            content=doc,
            headers={
                "Content-Disposition": f"attachment; filename={doc['filename']}_export.json"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to export document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/visualizations")
async def get_available_visualizations():
    """Get list of all available visualizations"""
    return {
        "visualizations": ALL_VISUALIZATIONS
    }

@router.get("/documents")
async def list_documents(limit: int = 20):
    """Get list of recent documents"""
    try:
        docs = doc_repo.get_all_documents(limit=limit)
        return {"documents": docs}
    except Exception as e:
        logger.error(f"Failed to list documents: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document"""
    try:
        success = doc_repo.delete_document(document_id)
        if not success:
            raise HTTPException(status_code=404, detail="Document not found")
        return {"message": "Document deleted", "document_id": document_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
