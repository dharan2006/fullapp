from backend.intelligence.graph_builders.base import BaseGraphBuilder
from backend.core.schemas.study_notes import StudyNotesExtraction
from backend.utils.logger import logger

class StudyNotesGraphBuilder(BaseGraphBuilder):
    def build(self, extraction: StudyNotesExtraction, document_id: str):
        if not extraction.concepts:
            return
            
        logger.info(f"🏗️ Building graph for doc {document_id}: {len(extraction.concepts)} concepts")
        
        # Cypher query to merge concepts
        merge_nodes_query = """
        UNWIND $concepts AS c
        MERGE (n:Concept {name: c.name})
        SET n.definition = c.definition,
            n.category = c.category,
            n.importance = c.importance,
            n.document_id = $doc_id
        """
        
        node_params = {
            "concepts": [c.model_dump() for c in extraction.concepts],
            "doc_id": document_id
        }
        self.db.query(merge_nodes_query, node_params)
        
        # Cypher query to merge relationships
        if extraction.relationships:
            merge_rels_query = """
            UNWIND $rels AS r
            MATCH (a:Concept {name: r.source})
            MATCH (b:Concept {name: r.target})
            MERGE (a)-[rel:RELATES_TO {type: r.type}]->(b)
            SET rel.description = r.description,
                rel.document_id = $doc_id
            """
            
            rel_params = {
                "rels": [r.model_dump() for r in extraction.relationships],
                "doc_id": document_id
            }
            self.db.query(merge_rels_query, rel_params)
            
        logger.info("✅ Graph build complete")
