import os
import json
import time
import re
from typing import Any, Dict, List, Optional, Type, TypeVar, Union, Tuple
import ollama
from pydantic import BaseModel, ValidationError
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

T = TypeVar("T", bound=BaseModel)

class LLMClient:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = os.getenv("OLLAMA_MODEL", "llama3:latest")
        self.temperature = float(os.getenv("LLM_TEMPERATURE", "0.2"))
        
        # Configure the ollama client
        self.client = ollama.Client(host=self.base_url)
        logger.info(f"Initialized LLMClient with model={self.model}, url={self.base_url}")

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            logger.info(f"Sending request to {self.model}...")
            response = self.client.chat(
                model=self.model,
                messages=messages,
                options={"temperature": self.temperature}
            )
            return response["message"]["content"]
        except Exception as e:
            logger.error(f"LLM Generation failed: {e}")
            raise

    def generate_structured(
        self, 
        prompt: str, 
        schema_class: Type[T], 
        system_prompt: Optional[str] = None,
        max_retries: int = 2
    ) -> Tuple[Optional[T], dict]:
        """
        Generates structured data and returns (result, status_dict)
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                # Add guidance for strict JSON
                format_prompt = f"{prompt}\n\nStrictly return ONLY JSON mapping to this schema:\n{json.dumps(schema_class.model_json_schema(), indent=2)}\nDo not include any markdown formatting or explanations."
                
                raw_response = self.generate(format_prompt, system_prompt)
                json_content = self._extract_json(raw_response)
                
                # Attempt to repair common JSON errors if needed (simple quote replacement)
                # This is a basic repair, but helpful for LLMs that use single quotes
                if "'" in json_content and '"' not in json_content:
                     json_content = json_content.replace("'", '"')
                
                # Debug logging specifically for extraction failures
                # Debug logging specifically for extraction failures
                logger.debug(f"DEBUG - Raw LLM Output (Attempt {attempt+1}): {json_content[:1000]}")

                data = json.loads(json_content)
                result = schema_class.model_validate(data)
                
                # Calculate simple status
                status = {"status": "ok", "overall": "success", "attempt": attempt + 1}
                for field in schema_class.model_fields:
                    val = getattr(result, field)
                    count = len(val) if isinstance(val, list) else (1 if val else 0)
                    status[field] = {"status": "ok", "count": count}
                    
                return result, status

            except (ValidationError, json.JSONDecodeError) as e:
                last_error = e
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                time.sleep(1) # Small delay before retry
            except Exception as e:
                logger.error(f"Unexpected error in generate_structured: {e}")
                raise

        # If all retries fail, try partial parsing or return error
        logger.error(f"All {max_retries} attempts failed. Last error: {last_error}")
        return None, {"status": "failed", "error": str(last_error), "overall": "failed"}

    def _extract_json(self, text: str) -> str:
        try:
            # 1. Remove markdown code blocks if present (```json ... ```)
            text = re.sub(r'```(?:json)?\s*(.*?)\s*```', r'\1', text, flags=re.DOTALL)
            
            # 2. Look for the first { and the last }
            start = text.find("{")
            end = text.rfind("}")
            if start != -1 and end != -1:
                return text[start:end+1].strip()
            return text.strip()
        except Exception:
            return text.strip()
