from database.mongodb_client import MongoDBClient
from datetime import datetime
import logging
from typing import Optional, Dict, Any, List
import uuid
import secrets
import string

logger = logging.getLogger(__name__)

def generate_share_id(length: int = 8) -> str:
    """Generate short shareable ID like 'abc12345'"""
    chars = string.ascii_lowercase + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))

class DocumentRepository:
    """CRUD operations for documents using MongoDB"""
    
    def __init__(self, mongo_client: MongoDBClient = None):
        self.mongo = mongo_client or MongoDBClient()
        self.collection = self.mongo.documents
        # Create indexes
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Create necessary indexes"""
        try:
            self.collection.create_index("id", unique=True)
            self.collection.create_index("share_id", unique=True, sparse=True)
            self.collection.create_index("created_at")
        except Exception as e:
            logger.warning(f"Index creation warning: {e}")
    
    def create_document(
        self, 
        document_id: str, 
        filename: str, 
        scenario: str, 
        raw_text: str,
        selected_visualizations: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Create document in MongoDB"""
        share_id = generate_share_id()
        
        doc = {
            "id": document_id,
            "share_id": share_id,
            "filename": filename,
            "scenario": scenario,
            "raw_text": raw_text,
            "status": "pending",
            "selected_visualizations": selected_visualizations or [],
            "visualization_data": {},
            "graph_data": {"nodes": [], "edges": []},
            "extraction_status": {},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        self.collection.insert_one(doc)
        logger.info(f"Document {document_id} created with share_id: {share_id}")
        return doc
    
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Fetch document by ID"""
        doc = self.collection.find_one({"id": document_id}, {"_id": 0})
        return doc
    
    def get_document_by_share_id(self, share_id: str) -> Optional[Dict[str, Any]]:
        """Fetch document by shareable link ID"""
        doc = self.collection.find_one({"share_id": share_id}, {"_id": 0, "raw_text": 0})
        return doc
    
    def update_status(self, document_id: str, status: str):
        """Update document processing status"""
        self.collection.update_one(
            {"id": document_id},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )
        logger.info(f"Document {document_id} status: {status}")
    
    def update_analysis_results(
        self, 
        document_id: str, 
        extraction_status: dict, 
        graph_stats: dict,
        visualization_data: Optional[dict] = None
    ):
        """Store analysis metadata including visualization data"""
        self.collection.update_one(
            {"id": document_id},
            {"$set": {
                "extraction_status": extraction_status,
                "graph_stats": graph_stats,
                "visualization_data": visualization_data or {},
                "analyzed_at": datetime.utcnow()
            }}
        )
    
    def update_graph_data(self, document_id: str, nodes: list, edges: list):
        """Store knowledge graph data"""
        self.collection.update_one(
            {"id": document_id},
            {"$set": {
                "graph_data": {"nodes": nodes, "edges": edges},
                "updated_at": datetime.utcnow()
            }}
        )
        logger.info(f"Document {document_id} graph updated: {len(nodes)} nodes, {len(edges)} edges")
    
    def get_graph_data(self, document_id: str) -> dict:
        """Fetch graph visualization data"""
        doc = self.collection.find_one(
            {"id": document_id}, 
            {"_id": 0, "graph_data": 1}
        )
        if doc and "graph_data" in doc:
            return doc["graph_data"]
        return {"nodes": [], "edges": []}
    
    def get_visualization_data(self, document_id: str) -> Dict[str, Any]:
        """Fetch all visualization data for a document"""
        doc = self.collection.find_one(
            {"id": document_id}, 
            {"_id": 0, "visualization_data": 1}
        )
        if doc and "visualization_data" in doc:
            return doc["visualization_data"]
        return {}
    
    def add_visualization(self, document_id: str, viz_type: str, data: dict):
        """Add a single visualization result"""
        self.collection.update_one(
            {"id": document_id},
            {"$set": {f"visualization_data.{viz_type}": data}}
        )
        logger.info(f"Document {document_id} visualization added: {viz_type}")
    
    def get_all_documents(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent documents list"""
        docs = self.collection.find(
            {},
            {"_id": 0, "raw_text": 0, "graph_data": 0, "visualization_data": 0}
        ).sort("created_at", -1).limit(limit)
        return list(docs)
    
    def delete_document(self, document_id: str) -> bool:
        """Delete a document"""
        result = self.collection.delete_one({"id": document_id})
        return result.deleted_count > 0
    
    def export_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Export full document data for JSON download"""
        doc = self.collection.find_one({"id": document_id}, {"_id": 0})
        if doc:
            # Convert datetime to string for JSON export
            if "created_at" in doc:
                doc["created_at"] = doc["created_at"].isoformat()
            if "updated_at" in doc:
                doc["updated_at"] = doc["updated_at"].isoformat()
            if "analyzed_at" in doc:
                doc["analyzed_at"] = doc["analyzed_at"].isoformat()
        return doc
