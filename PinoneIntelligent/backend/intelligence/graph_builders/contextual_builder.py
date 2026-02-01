from intelligence.graph_builders.base import BaseGraphBuilder
from database.repositories.document_repo import DocumentRepository
from intelligence.llm.client import LLMClient
import logging
from typing import List, Dict
import uuid

logger = logging.getLogger(__name__)

class ContextualGraphBuilder(BaseGraphBuilder):
    """
    Builds knowledge graph using contextual proximity method
    - Extracts concept pairs from text chunks
    - Weights by semantic relationship (W1) + contextual proximity (W2)
    - Stores graph data in MongoDB (not Neo4j)
    """
    
    def __init__(self, doc_repo: DocumentRepository, llm_client: LLMClient):
        self.doc_repo = doc_repo
        self.llm = llm_client
        self.w1_weight = 1.0  # Semantic relationship
        self.w2_weight = 0.3  # Contextual proximity weight

    def build(self, document_id: str, text: str) -> dict:
        """Build graph using chunk-based concept extraction"""
        logger.info(f"Building contextual graph for document {document_id}")
        
        # Step 1: Chunk the text
        chunks = self._chunk_text(text)
        logger.info(f"Created {len(chunks)} chunks")
        
        # Step 2: Extract concept pairs from each chunk
        all_concepts = []
        for idx, chunk in enumerate(chunks):
            concepts = self._extract_concepts_from_chunk(chunk, idx)
            all_concepts.extend(concepts)
        
        # Step 3: Build weighted graph
        graph_data = self._build_weighted_graph(all_concepts, chunks)
        
        # Step 4: Store in MongoDB (via repository)
        stats = self._store_graph(document_id, graph_data)
        
        return stats
    
    def _chunk_text(self, text: str, chunk_size: int = 2000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start += (chunk_size - overlap)
        
        return chunks
    
    def _extract_concepts_from_chunk(self, chunk_text: str, chunk_id: int) -> List[Dict]:
        """
        Extract concept pairs using LLMClient
        Returns: [{"concept1": "...", "concept2": "...", "relationship": "...", "chunk_id": ...}]
        """
        system_prompt = """You are a knowledge graph extraction expert. 
Extract key concepts and their relationships from the text.

Return ONLY a JSON array of concept pairs in this format:
[
  {"concept1": "diabetes", "concept2": "insulin", "relationship": "requires"},
  {"concept1": "blood sugar", "concept2": "glucose monitoring", "relationship": "measured_by"}
]

Rules:
1. Extract meaningful concepts (not generic words)
2. Identify clear relationships between concepts
3. Return valid JSON only, no markdown or explanations
"""
        
        prompt = f"Text:\n{chunk_text}"
        
        try:
            response = self.llm.generate(prompt, system_prompt=system_prompt)
            concepts = self._parse_llm_json(response)
            
            # Add chunk_id and default weight
            valid_concepts = []
            for concept in concepts:
                if "concept1" in concept and "concept2" in concept:
                    concept["chunk_id"] = chunk_id
                    concept["weight_w1"] = self.w1_weight
                    valid_concepts.append(concept)
            
            return valid_concepts
            
        except Exception as e:
            logger.error(f"Failed to extract concepts from chunk {chunk_id}: {e}")
            return []
    
    def _build_weighted_graph(self, all_concepts: List[Dict], chunks: List[str]) -> Dict:
        """
        Build graph with filtered W1 + W2 weighting
        """
        edges = {}  # (source, target) -> {"relationships": [...], "weight": float}
        nodes = set()
        
        # Add W1 edges (explicit LLM relationships)
        for concept in all_concepts:
            c1, c2 = concept["concept1"].strip().lower(), concept["concept2"].strip().lower()
            if not c1 or not c2: continue
            
            nodes.add(c1)
            nodes.add(c2)
            
            edge_key = tuple(sorted([c1, c2]))  # Undirected semantic edge base
            
            if edge_key not in edges:
                edges[edge_key] = {"relationships": [], "weight": 0, "chunks": set()}
            
            if "relationship" in concept:
                edges[edge_key]["relationships"].append(concept["relationship"])
            
            edges[edge_key]["weight"] += concept["weight_w1"]
            edges[edge_key]["chunks"].add(concept["chunk_id"])
        
        # Add W2 edges (contextual proximity) with filtering
        chunk_concepts = {}  # chunk_id -> [concepts]
        for concept in all_concepts:
            cid = concept["chunk_id"]
            if cid not in chunk_concepts:
                chunk_concepts[cid] = set()
            chunk_concepts[cid].add(concept["concept1"].strip().lower())
            chunk_concepts[cid].add(concept["concept2"].strip().lower())
        
        MIN_COOCCURRENCE_COUNT = 3
        chunk_concept_counts = {}

        for chunk_id, concepts_in_chunk in chunk_concepts.items():
            concepts_list = list(concepts_in_chunk)
            for i, c1 in enumerate(concepts_list):
                for c2 in concepts_list[i+1:]:
                    edge_key = tuple(sorted([c1, c2]))
                    
                    if edge_key not in chunk_concept_counts:
                         chunk_concept_counts[edge_key] = 0
                    chunk_concept_counts[edge_key] += 1
        
        # Only add W2 weight if co-occurrence threshold is met
        for edge_key, count in chunk_concept_counts.items():
            if count >= MIN_COOCCURRENCE_COUNT:
                if edge_key not in edges:
                     edges[edge_key] = {"relationships": [], "weight": 0, "chunks": set()}
                     nodes.add(edge_key[0])
                     nodes.add(edge_key[1])
                
                edges[edge_key]["weight"] += (self.w2_weight * count)
        
        return {
            "nodes": list(nodes),
            "edges": edges
        }
    
    def _store_graph(self, document_id: str, graph_data: Dict) -> dict:
        """Store weighted graph in MongoDB via repository"""
        stats = {"nodes": 0, "edges": 0, "filtered_edges": 0}
        
        MIN_WEIGHT_THRESHOLD = 1.0
        
        # Convert to node/edge format for frontend
        nodes_list = []
        edges_list = []
        
        # Create node objects
        for concept_name in graph_data["nodes"]:
            node_id = f"concept_{self._sanitize_id(concept_name)}"
            nodes_list.append({
                "id": node_id,
                "label": concept_name,
                "type": "ContextualConcept",
                "confidence": 1.0
            })
            stats["nodes"] += 1
        
        # Create edge objects
        for (source, target), edge_data in graph_data["edges"].items():
            if edge_data["weight"] < MIN_WEIGHT_THRESHOLD:
                stats["filtered_edges"] += 1
                continue

            source_id = f"concept_{self._sanitize_id(source)}"
            target_id = f"concept_{self._sanitize_id(target)}"
            
            # Determine relationship type
            has_semantic_rel = bool(edge_data["relationships"])
            if has_semantic_rel:
                rel_label = ", ".join(set(edge_data["relationships"]))
            else:
                rel_label = "contextual_proximity"
            
            edges_list.append({
                "source": source_id,
                "target": target_id,
                "relation": "RELATED",
                "relationships": rel_label,
                "weight": edge_data["weight"]
            })
            stats["edges"] += 1
        
        # Store in MongoDB
        self.doc_repo.update_graph_data(document_id, nodes_list, edges_list)
        
        logger.info(f"Stored contextual graph: {stats['nodes']} nodes, {stats['edges']} edges (filtered {stats['filtered_edges']} weak edges)")
        return stats
    
    def _parse_llm_json(self, llm_output: str) -> List[Dict]:
        """Parse LLM JSON output"""
        import json
        import re
        try:
            # Clean markdown if present
            text = re.sub(r'```(?:json)?\s*(.*?)\s*```', r'\1', llm_output, flags=re.DOTALL)
            start = text.find("[")
            end = text.rfind("]")
            if start != -1 and end != -1:
                text = text[start:end+1]
            return json.loads(text)
        except:
            logger.error(f"Failed to parse LLM output: {llm_output[:200]}")
            return []
    
    def _sanitize_id(self, text: str) -> str:
        """Sanitize ID"""
        import re
        sanitized = re.sub(r'[^a-zA-Z0-9\s_-]', '', text)
        return sanitized.lower().strip().replace(' ', '_')[:50]
