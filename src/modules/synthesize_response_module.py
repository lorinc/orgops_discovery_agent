"""
Purpose: Generates coherent, empathetic responses by combining all processed intents.

Role: Final stage of the Triage → Act → Synthesize pipeline. Creates user-facing
      responses that acknowledge sentiment, confirm updates, and answer queries.

Assumptions:
- Receives sentiment, complaints, confirmations, and query answers
- Returns a single, well-formed final response
- Must show empathy when user is frustrated
"""

import dspy
from src.signatures import SynthesizeResponseSignature


class SynthesizeResponseModule(dspy.Module):
    """
    Purpose: Synthesizes final user-facing responses from processed intents.
    
    Role: Combines sentiment acknowledgment, update confirmations, and query answers
          into a single, coherent, empathetic response.
    
    Assumptions:
    - sentiment is one of: 'frustrated', 'neutral', 'pleased', etc.
    - contextual_complaint, confirmation_summary, new_query_answer may be empty strings
    - Returns SynthesizeResponseSignature with final_response
    - Must show empathy (apology/understanding) when user is frustrated
    """
    
    def __init__(self):
        super().__init__()
        self.prog = dspy.ChainOfThought(SynthesizeResponseSignature)
    
    def forward(self, sentiment: str, contextual_complaint: str, 
                confirmation_summary: str, new_query_answer: str):
        """
        Purpose: Generate final response combining all intent processing results.
        
        Role: Main execution method for response synthesis.
        
        Assumptions:
        - sentiment indicates user's emotional state
        - Other fields may be empty if not applicable
        - Returns final_response that addresses all relevant intents
        """
        result = self.prog(
            sentiment=sentiment,
            contextual_complaint=contextual_complaint,
            confirmation_summary=confirmation_summary,
            new_query_answer=new_query_answer
        )
        
        # Check empathy if the user is frustrated
        if sentiment.lower() in ["frustrated", "angry", "upset", "annoyed"]:
            has_empathy = any(word in result.final_response.lower() 
                for word in ["sorry", "apologize", "apology", "understand", "frustration"])
            if not has_empathy:
                # Prepend empathy to response
                result.final_response = "I apologize for the frustration. " + result.final_response
        
        # Ensure response is not empty
        if not result.final_response or len(result.final_response.strip()) == 0:
            result.final_response = "I understand. Please continue."
        
        return result
