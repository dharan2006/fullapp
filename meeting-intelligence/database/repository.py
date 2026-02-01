from sqlalchemy.orm import Session
from .models import Document, DocumentAnalysis
from core.models import UniversalDocument, AnalysisResult
from core.types import ProcessingStatus, SourceType, ScenarioType

class DocumentRepository:
    """Repository for managing Document and Analysis persistence"""
    
    def __init__(self, db: Session):
        self.db = db

    def create_document(self, doc_model: UniversalDocument) -> Document:
        """Persist a new document"""
        db_doc = Document(
            id=doc_model.id,
            source_type=doc_model.source_type.value,
            scenario=doc_model.scenario.value if doc_model.scenario else None,
            title=doc_model.metadata.title,
            raw_text=doc_model.raw_text,
            meta_data=doc_model.metadata.extra,
            status=ProcessingStatus.PENDING.value
        )
        self.db.add(db_doc)
        self.db.commit()
        self.db.refresh(db_doc)
        return db_doc

    def update_status(self, doc_id: str, status: ProcessingStatus):
        """Update document processing status"""
        db_doc = self.db.query(Document).filter(Document.id == doc_id).first()
        if db_doc:
            db_doc.status = status.value
            self.db.commit()

    def save_analysis(self, result: AnalysisResult):
        """Save analysis results and update document status"""
        # Update document status
        self.update_status(result.document_id, ProcessingStatus.COMPLETED)
        
        # Check if analysis already exists (retry logic might cause duplicates)
        existing = self.db.query(DocumentAnalysis).filter(DocumentAnalysis.document_id == result.document_id).first()
        if existing:
            # Update existing
            existing.summary = result.summary
            existing.structured_data = result.structured_data
            existing.graph_data = result.graph.to_dict()
        else:
            # Create new
            db_analysis = DocumentAnalysis(
                document_id=result.document_id,
                summary=result.summary,
                structured_data=result.structured_data,
                graph_data=result.graph.to_dict()
            )
            self.db.add(db_analysis)
        
        self.db.commit()
        
    def get_document(self, doc_id: str) -> Document:
        return self.db.query(Document).filter(Document.id == doc_id).first()
