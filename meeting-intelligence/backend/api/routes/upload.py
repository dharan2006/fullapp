from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from backend.core.types import ScenarioType
from backend.utils.text_parser import extract_text_from_file
from backend.orchestration.router import ScenarioRouter
from backend.utils.logger import logger
import uuid

router = APIRouter()

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    scenario: ScenarioType = Form(...)
):
    doc_id = str(uuid.uuid4())
    logger.info(f"📤 Processing upload: {file.filename} [{scenario}] ID: {doc_id}")
    
    # 1. Extract Text
    text = await extract_text_from_file(file)
    
    try:
        # 2. Extract Data (Intelligence)
        extractor = ScenarioRouter.get_extractor(scenario)
        extraction = extractor.extract(text)
        
        # 3. Build Graph (Database)
        builder = ScenarioRouter.get_builder(scenario)
        builder.build(extraction, doc_id)
        
        return {
            "status": "success", 
            "message": "Processed successfully",
            "document_id": doc_id,
            "data_preview": extraction.model_dump()
        }
        
    except Exception as e:
        logger.error(f"❌ Pipeline failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
