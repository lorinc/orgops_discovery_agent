"""
Purpose: Analyzes user utterances to deconstruct them into multiple intents.

Role: First stage of the Triage → Act → Synthesize pipeline. Identifies sentiment,
      factual corrections, contextual complaints, and new queries.

Assumptions:
- Receives chat history and user utterance as strings
- Returns structured intent analysis via TriageSignature
- Used by OrganizationalMapperAgent to determine next actions
"""

import dspy
from src.signatures import TriageSignature


class TriageModule(dspy.Module):
    """
    Purpose: Deconstructs user utterances into component intents.
    
    Role: Analyzes user input to identify sentiment, corrections, complaints, and queries.
          First stage in the multi-intent processing pipeline.
    
    Assumptions:
    - chat_history is a formatted string of recent conversation
    - user_utterance is the latest user message
    - Returns TriageSignature output with all intent fields populated
    """
    
    def __init__(self):
        super().__init__()
        self.prog = dspy.ChainOfThought(TriageSignature)
    
    def forward(self, chat_history: str, user_utterance: str):
        """
        Purpose: Analyze user utterance and extract multiple intents.
        
        Role: Main execution method for triage analysis.
        
        Assumptions:
        - chat_history and user_utterance are non-empty strings
        - Returns TriageSignature result with sentiment, corrections, complaints, queries
        """
        result = self.prog(
            chat_history=chat_history,
            user_utterance=user_utterance
        )
        
        # Validate that sentiment is populated
        if not result.sentiment or len(result.sentiment.strip()) == 0:
            # Set default if missing
            result.sentiment = "neutral"
        
        return result
