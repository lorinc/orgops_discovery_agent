"""
DSPy Signatures for H-001 Multi-Intent Conversational Agent.

Signatures define the input/output interface for DSPy modules.
"""

from .triage import TriageSignature
from .extract_info import ExtractInfoSignature
from .update_model import UpdateModelSignature
from .synthesize_response import SynthesizeResponseSignature
from .response_effectiveness import ResponseEffectiveness

__all__ = [
    'TriageSignature',
    'ExtractInfoSignature',
    'UpdateModelSignature',
    'SynthesizeResponseSignature',
    'ResponseEffectiveness',
]
