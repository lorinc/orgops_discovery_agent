"""
Extract new organizational information from user utterances.

This signature identifies and extracts new facts (teams, tools, processes, problems)
from user statements to populate the canonical model.
"""

import dspy


class ExtractInfoSignature(dspy.Signature):
    """
    Extract new organizational information from user utterance.
    
    Identify teams, tools, processes, problems, data flows, and systemic issues
    mentioned in the user's statement. Return structured information to add to
    the canonical model.
    """
    
    chat_history: str = dspy.InputField(
        desc="Recent conversation history for context"
    )
    user_utterance: str = dspy.InputField(
        desc="The user's current statement"
    )
    current_model_json: str = dspy.InputField(
        desc="Current state of the organizational model as JSON"
    )
    
    extracted_info: str = dspy.OutputField(
        desc="Structured description of new information to add to the model"
    )
    has_new_info: str = dspy.OutputField(
        desc="'yes' if new information was found, 'no' if utterance is just a query or complaint"
    )
