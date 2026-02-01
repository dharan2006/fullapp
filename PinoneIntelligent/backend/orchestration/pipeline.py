from intelligence.llm.client import LLMClient
from intelligence.extractors.visualization_extractor import VisualizationExtractor, DOCUMENT_VISUALIZATIONS
from database.repositories.document_repo import DocumentRepository
from database.mongodb_client import MongoDBClient
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

class AnalysisPipeline:
    """Orchestrates the complete analysis workflow using MongoDB"""
    
    def __init__(self, llm_client: LLMClient, doc_repo: DocumentRepository = None):
        self.llm = llm_client
        self.doc_repo = doc_repo or DocumentRepository()
        self.viz_extractor = VisualizationExtractor(llm_client)
    
    def analyze_document(
        self, 
        document_id: str, 
        build_knowledge_graph: bool = True,
        selected_visualizations: Optional[List[str]] = None
    ) -> dict:
        """
        Complete analysis pipeline with multi-visualization support
        
        Args:
            document_id: Document UUID
            build_knowledge_graph: Whether to build the knowledge graph
            selected_visualizations: List of visualization types to generate
        """
        logger.info(f"Starting analysis for document {document_id}")
        
        try:
            # Step 1: Fetch document
            import time
            doc = None
            for _ in range(3):
                doc = self.doc_repo.get_document(document_id)
                if doc:
                    break
                time.sleep(0.5)
                
            if not doc:
                raise ValueError(f"Document {document_id} not found in database after retries")
            
            # Update status
            self.doc_repo.update_status(document_id, "analyzing")
            
            extraction_status = {"overall": "success"}
            visualization_data = {}
            graph_stats = {"nodes": 0, "edges": 0}
            
            # Step 2: Build Knowledge Graph (optional now!)
            if build_knowledge_graph:
                from intelligence.graph_builders.contextual_builder import ContextualGraphBuilder
                builder = ContextualGraphBuilder(self.doc_repo, self.llm)
                
                logger.info("Building contextual knowledge graph...")
                graph_stats = builder.build(document_id, doc['raw_text'])
            
            # Step 3: Extract additional visualizations
            if selected_visualizations:
                # Filter out knowledge_graph as it's handled above
                viz_to_extract = [v for v in selected_visualizations if v != 'knowledge_graph']
                
                if viz_to_extract:
                    logger.info(f"Extracting visualizations: {viz_to_extract}")
                    viz_results = self.viz_extractor.extract_multiple(
                        doc['raw_text'], 
                        viz_to_extract
                    )
                    visualization_data = viz_results.get("visualizations", {})
                    
                    # Update extraction status with viz results
                    extraction_status["visualizations"] = viz_results.get("summary", {})
            
            # Step 4: Update document with results
            self.doc_repo.update_analysis_results(
                document_id,
                extraction_status=extraction_status,
                graph_stats=graph_stats,
                visualization_data=visualization_data
            )
            
            # Determine final status
            if extraction_status.get('overall') == 'partial':
                final_status = "completed_partial"
            else:
                final_status = "completed"
            
            self.doc_repo.update_status(document_id, final_status)
            
            logger.info(f"Analysis complete: {final_status}")
            
            return {
                "status": final_status,
                "extraction_status": extraction_status,
                "graph_stats": graph_stats,
                "visualization_data": visualization_data,
                "document_id": document_id
            }
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}", exc_info=True)
            self.doc_repo.update_status(document_id, "failed")
            raise
    
    def get_available_visualizations(self, document_type: str) -> List[str]:
        """Get list of available visualizations for a document type"""
        return DOCUMENT_VISUALIZATIONS.get(document_type, ["knowledge_graph"])
