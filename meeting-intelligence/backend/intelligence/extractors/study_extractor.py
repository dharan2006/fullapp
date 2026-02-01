import re
import json
from backend.intelligence.extractors.base import BaseExtractor
from backend.intelligence.llm.prompts.study_notes import STUDY_NOTES_PROMPT
from backend.core.schemas.study_notes import StudyNotesExtraction
from backend.utils.logger import logger

class StudyNotesExtractor(BaseExtractor):
    def extract(self, text: str) -> StudyNotesExtraction:
        # Limit text if needed or handle chunking upstream. 
        # For simplicity assuming text fits context or is pre-chunked.
        prompt = STUDY_NOTES_PROMPT.format(text=text[:10000]) # Safety cap
        
        response_text = self.llm.generate(prompt)
        
        try:
            # Clean JSON
            response_text = re.sub(r'```json\s*', '', response_text)
            response_text = re.sub(r'```\s*', '', response_text)
            response_text = response_text.strip()
            
            data = json.loads(response_text)
            return StudyNotesExtraction(**data)
        except Exception as e:
            logger.error(f"❌ Validation failed: {e}")
            logger.error(f"Raw response: {response_text}")
            # Return empty or raise
            return StudyNotesExtraction(concepts=[], relationships=[])
