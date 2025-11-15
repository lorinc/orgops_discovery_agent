"""
DSPy Modules for H-001 Multi-Intent Conversational Agent.

Modules implement the logic for each stage of the pipeline.
"""

from .triage_module import TriageModule
from .extract_info_module import ExtractInfoModule
from .update_model_module import UpdateModelModule
from .synthesize_response_module import SynthesizeResponseModule
from .response_metric_module import ResponseMetricModule
from .organizational_mapper_agent import OrganizationalMapperAgent

# H-002 Basic Extraction Module
from .basic_extractor import (
    BasicExtractor,
    BasicGraph,
    BasicPersona,
    BasicToolFunction,
    BasicOutput,
    BasicActivity,
    BasicQuality,
    extract_from_text,
)

__all__ = [
    'TriageModule',
    'ExtractInfoModule',
    'UpdateModelModule',
    'SynthesizeResponseModule',
    'ResponseMetricModule',
    'OrganizationalMapperAgent',
    # H-002
    'BasicExtractor',
    'BasicGraph',
    'BasicPersona',
    'BasicToolFunction',
    'BasicOutput',
    'BasicActivity',
    'BasicQuality',
    'extract_from_text',
]
