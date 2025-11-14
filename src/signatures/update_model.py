"""
UpdateModel signature for applying corrections to canonical model.

Per DOC_STANDARDS.md: This docstring is for humans/AI.
The Signature's docstring is functional (LLM instructions only).
"""

import dspy


class UpdateModelSignature(dspy.Signature):
    """Given a factual correction, applies it to the current canonical model 
    and returns the updated model."""
    
    current_model_json = dspy.InputField(desc="The canonical model as a JSON string.")
    factual_correction = dspy.InputField(desc="The correction to apply.")
    
    thought = dspy.OutputField(
        desc="Think step-by-step. How does the correction change the model? What is the old value? What is the new value?"
    )
    updated_model_json = dspy.OutputField(
        desc="The new, updated canonical model as a JSON string."
    )
    confirmation_summary = dspy.OutputField(
        desc="A brief summary of the change made. (e.g., 'Changed 'marketing' type from 'team' to 'tool')."
    )
