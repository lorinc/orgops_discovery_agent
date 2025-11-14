"""
Purpose: Applies factual corrections to the canonical organizational model.

Role: Second stage of the Triage → Act → Synthesize pipeline. Updates the model
      based on user corrections identified by TriageModule.

Assumptions:
- Receives current model as JSON string and factual correction text
- Returns updated model as JSON string with confirmation summary
- JSON must be valid and parseable
"""

import dspy
import json
from src.signatures import UpdateModelSignature


def is_valid_json(s: str) -> bool:
    """Helper function to validate JSON strings."""
    try:
        json.loads(s)
        return True
    except json.JSONDecodeError:
        return False


class UpdateModelModule(dspy.Module):
    """
    Purpose: Updates the canonical organizational model based on factual corrections.
    
    Role: Processes corrections from TriageModule and applies them to the model state.
          Ensures model updates are valid JSON and provides confirmation summaries.
    
    Assumptions:
    - current_model_json is a valid JSON string
    - factual_correction is a non-empty correction statement
    - Returns UpdateModelSignature with valid JSON and confirmation
    """
    
    def __init__(self):
        super().__init__()
        self.prog = dspy.ChainOfThought(UpdateModelSignature)
    
    def forward(self, current_model_json: str, factual_correction: str):
        """
        Purpose: Apply a factual correction to the canonical model.
        
        Role: Main execution method for model updates.
        
        Assumptions:
        - current_model_json is valid JSON
        - factual_correction describes the change to make
        - Returns updated model JSON and confirmation summary
        """
        result = self.prog(
            current_model_json=current_model_json,
            factual_correction=factual_correction
        )
        
        # Validate that the output is valid JSON
        if not is_valid_json(result.updated_model_json):
            # Fallback to current model if invalid
            result.updated_model_json = current_model_json
            result.confirmation_summary = "Error: Could not update model (invalid JSON generated)"
        
        # Ensure confirmation summary is provided
        if not result.confirmation_summary or len(result.confirmation_summary.strip()) == 0:
            result.confirmation_summary = "Model updated"
        
        return result
