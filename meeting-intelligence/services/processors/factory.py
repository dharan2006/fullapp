"""
Processor Factory - Routes documents to correct processor based on scenario
"""
from typing import Dict, Type
from core.types import ScenarioType, SourceType
from core.models import UniversalDocument
from services.processors.base import BaseProcessor
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ProcessorFactory:
    """Factory for creating scenario-specific processors"""
    
    _processors: Dict[ScenarioType, Type[BaseProcessor]] = {}
    
    @classmethod
    def register(cls, scenario: ScenarioType, processor_class: Type[BaseProcessor]):
        cls._processors[scenario] = processor_class
        logger.info(f"📝 Registered processor: {processor_class.__name__} for {scenario.value}")
    
    @classmethod
    def create(cls, scenario: ScenarioType, llm_service=None) -> BaseProcessor:
        processor_class = cls._processors.get(scenario)
        if not processor_class:
            raise ValueError(f"No processor registered for scenario: {scenario.value}")
        return processor_class(llm_service=llm_service)
    
    @classmethod
    def get_available_scenarios(cls) -> list[ScenarioType]:
        return list(cls._processors.keys())

class DocumentRouter:
    """Routes documents based on source and scenario"""
    
    @staticmethod
    def route(document: UniversalDocument, llm_service=None) -> BaseProcessor:
        # Webhook = Always a meeting
        if document.source_type == SourceType.WEBHOOK:
            logger.info("🔀 Webhook detected → Routing to MEETING processor")
            # Ensure it is registered, otherwise fallback to generic if implementation missing
            if ScenarioType.MEETING in ProcessorFactory._processors:
                return ProcessorFactory.create(ScenarioType.MEETING, llm_service)
        
        # Upload = Require scenario
        if document.source_type == SourceType.UPLOAD:
            if not document.scenario:
                raise ValueError("Document uploaded without scenario selection.")
            logger.info(f"🔀 Upload with scenario: {document.scenario.value}")
            return ProcessorFactory.create(document.scenario, llm_service)
            
        raise ValueError(f"Unknown source or scenario logic for: {document.source_type}")

def processor(scenario: ScenarioType):
    """Decorator to auto-register processors"""
    def decorator(processor_class: Type[BaseProcessor]):
        ProcessorFactory.register(scenario, processor_class)
        return processor_class
    return decorator
