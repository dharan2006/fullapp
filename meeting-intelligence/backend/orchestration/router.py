from typing import Any
from backend.core.types import ScenarioType
from backend.intelligence.extractors.study_extractor import StudyNotesExtractor
from backend.intelligence.graph_builders.study_builder import StudyNotesGraphBuilder

class ScenarioRouter:
    @staticmethod
    def get_extractor(scenario: ScenarioType):
        if scenario == ScenarioType.STUDY_NOTES:
            return StudyNotesExtractor()
        # Add others...
        raise ValueError(f"No extractor for {scenario}")

    @staticmethod
    def get_builder(scenario: ScenarioType):
        if scenario == ScenarioType.STUDY_NOTES:
            return StudyNotesGraphBuilder()
        # Add others...
        raise ValueError(f"No builder for {scenario}")
