from intelligence.extractors.base import BaseExtractor
from intelligence.llm.client import LLMClient
from intelligence.llm.prompts.study_notes import STUDY_NOTES_EXTRACTION_PROMPT
from core.schemas.study_notes import StudyNotesExtraction
import logging
from typing import Tuple

logger = logging.getLogger(__name__)

class StudyNotesExtractor(BaseExtractor):
    """Extracts structured data from study notes"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
    
    def extract(self, text: str) -> Tuple[StudyNotesExtraction, dict]:
        """
        Extract entities from study notes
        """
        logger.info("Starting study notes extraction...")
        
        # Prepare prompt
        prompt = STUDY_NOTES_EXTRACTION_PROMPT.format(text=text[:8000])  # Limit context
        
        # Call LLM with validation
        extraction, status = self.llm.generate_structured(
            prompt=prompt,
            schema_class=StudyNotesExtraction,
            max_retries=2
        )
        
        if extraction is None:
            logger.error("Extraction completely failed")
            # Return empty extraction
            return StudyNotesExtraction(), {"status": "failed", "overall": "failed"}
        
        # Log results
        logger.info(f"Extraction complete: {status}")
        logger.info(f"Extracted: {len(extraction.concepts)} concepts, "
                   f"{len(extraction.definitions)} definitions, "
                   f"{len(extraction.formulas)} formulas, "
                   f"{len(extraction.relationships)} relationships")
        
        return extraction, status
