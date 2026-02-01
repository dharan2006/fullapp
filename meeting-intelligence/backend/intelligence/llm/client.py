import ollama
from backend.core.config import settings
from backend.utils.logger import logger

class LLMClient:
    def __init__(self):
        self.model = settings.OLLAMA_MODEL
        self.base_url = settings.OLLAMA_BASE_URL
        
    def generate(self, prompt: str, temperature: float = 0.2) -> str:
        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={"temperature": temperature}
            )
            return response['response'].strip()
        except Exception as e:
            logger.error(f"❌ LLM Generation failed: {e}")
            raise

llm_client = LLMClient()
