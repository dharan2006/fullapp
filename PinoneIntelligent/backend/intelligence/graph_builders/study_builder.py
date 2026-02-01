from intelligence.graph_builders.base import BaseGraphBuilder
from core.schemas.study_notes import StudyNotesExtraction
from database.neo4j_client import Neo4jClient
import logging
import re

logger = logging.getLogger(__name__)

class StudyNotesGraphBuilder(BaseGraphBuilder):
    """Builds knowledge graph from study notes extraction"""
    
    def __init__(self, neo4j_client: Neo4jClient):
        self.db = neo4j_client
    
    def build(self, document_id: str, extraction: StudyNotesExtraction) -> dict:
        """
        Build and store graph in Neo4j
        """
        logger.info(f"Building graph for document {document_id}")
        
        with self.db.session() as session:
            # Track created nodes
            node_map = {}  # concept_name -> node_id
            stats = {"nodes": 0, "edges": 0}
            
            # Create concept nodes
            for concept in extraction.concepts:
                node_id = self._create_concept_node(
                    session, document_id, concept
                )
                node_map[concept.name] = node_id
                node_map[concept.name.lower()] = node_id  # Case-insensitive lookup
                stats["nodes"] += 1
            
            # Create definition nodes
            for definition in extraction.definitions:
                node_id = self._create_definition_node(
                    session, document_id, definition
                )
                node_map[definition.term] = node_id
                node_map[definition.term.lower()] = node_id
                stats["nodes"] += 1
            
            # Create formula nodes
            for formula in extraction.formulas:
                node_id = self._create_formula_node(
                    session, document_id, formula
                )
                stats["nodes"] += 1
            
            # Create relationships
            for rel in extraction.relationships:
                # Find source and target nodes
                # Find source and target nodes with simple heuristic
                source_id = node_map.get(rel.source) or node_map.get(rel.source.lower())
                target_id = node_map.get(rel.target) or node_map.get(rel.target.lower())
                
                # Fallback: Try to find if relationship term is contained in any concept name (or vice versa)
                if not source_id:
                     for name, nid in node_map.items():
                         if rel.source.lower() in name.lower() or name.lower() in rel.source.lower():
                             source_id = nid
                             break
                
                if not target_id:
                     for name, nid in node_map.items():
                         if rel.target.lower() in name.lower() or name.lower() in rel.target.lower():
                             target_id = nid
                             break

                if source_id and target_id:
                    self._create_relationship(
                        session, source_id, target_id, rel
                    )
                    stats["edges"] += 1
                else:
                    logger.warning(
                        f"Skipping relationship: {rel.source} -> {rel.target} "
                        f"(source_found={bool(source_id)}, target_found={bool(target_id)})"
                    )
            
            logger.info(f"Graph built: {stats['nodes']} nodes, {stats['edges']} edges")
            return stats
    
    def _create_concept_node(self, session, doc_id: str, concept) -> str:
        """Create a Concept node in Neo4j"""
        node_id = f"concept_{self._sanitize_id(concept.name)}"
        
        query = """
        MATCH (d:Document {id: $doc_id})
        MERGE (c:Concept {id: $node_id})
        SET c.name = $name,
            c.definition = $definition,
            c.category = $category,
            c.importance = $importance,
            c.confidence = $confidence,
            c.source_span = $source_span
        MERGE (d)-[:HAS_CONCEPT]->(c)
        RETURN c.id as id
        """
        
        result = session.run(query, 
            doc_id=doc_id,
            node_id=node_id,
            name=concept.name,
            definition=concept.definition,
            category=concept.category,
            importance=concept.importance,
            confidence=concept.confidence,
            source_span=concept.source_span
        )
        
        return result.single()["id"]
    
    def _create_definition_node(self, session, doc_id: str, definition) -> str:
        """Create a Definition node"""
        node_id = f"def_{self._sanitize_id(definition.term)}"
        
        query = """
        MATCH (d:Document {id: $doc_id})
        MERGE (def:Definition {id: $node_id})
        SET def.term = $term,
            def.meaning = $meaning,
            def.confidence = $confidence
        MERGE (d)-[:HAS_DEFINITION]->(def)
        RETURN def.id as id
        """
        
        result = session.run(query,
            doc_id=doc_id,
            node_id=node_id,
            term=definition.term,
            meaning=definition.meaning,
            confidence=definition.confidence
        )
        
        return result.single()["id"]
    
    def _create_formula_node(self, session, doc_id: str, formula) -> str:
        """Create a Formula node"""
        node_id = f"formula_{self._sanitize_id(formula.name)}"
        
        query = """
        MATCH (d:Document {id: $doc_id})
        MERGE (f:Formula {id: $node_id})
        SET f.name = $name,
            f.formula = $formula,
            f.usage = $usage,
            f.confidence = $confidence
        MERGE (d)-[:HAS_FORMULA]->(f)
        RETURN f.id as id
        """
        
        result = session.run(query,
            doc_id=doc_id,
            node_id=node_id,
            name=formula.name,
            formula=formula.formula,
            usage=formula.usage,
            confidence=formula.confidence
        )
        
        return result.single()["id"]
    
    def _create_relationship(self, session, source_id: str, target_id: str, rel):
        """Create relationship between nodes"""
        # Map relationship type to Neo4j relation
        rel_type_map = {
            "contains": "CONTAINS",
            "depends_on": "DEPENDS_ON",
            "contrasts_with": "CONTRASTS_WITH",
            "relates_to": "RELATES_TO",
            "requires": "REQUIRES",
            "enables": "ENABLES"
        }
        
        relation_type = rel_type_map.get(rel.type.lower(), "RELATES_TO")
        
        query = f"""
        MATCH (source {{id: $source_id}})
        MATCH (target {{id: $target_id}})
        MERGE (source)-[r:{relation_type}]->(target)
        SET r.description = $description,
            r.confidence = $confidence
        RETURN r
        """
        
        session.run(query,
            source_id=source_id,
            target_id=target_id,
            description=rel.description,
            confidence=rel.confidence
        )
    
    def _sanitize_id(self, text: str) -> str:
        """Convert text to valid node ID"""
        sanitized = re.sub(r'[^a-zA-Z0-9\s_-]', '', text)
        sanitized = sanitized.lower().strip().replace(' ', '_')
        return sanitized[:50]
