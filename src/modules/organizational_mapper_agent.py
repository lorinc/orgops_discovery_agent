"""
Purpose: Main conversational agent for mapping organizational information.

Role: Orchestrates the Triage → Act → Synthesize pipeline to handle multi-intent
      user utterances while maintaining a canonical organizational model.

Assumptions:
- Receives user utterance, chat history, and current model state
- Returns final response and updated model state
- Handles sentiment, corrections, complaints, and queries in single utterances
"""

import dspy
from typing import Tuple
from src.modules import TriageModule, ExtractInfoModule, UpdateModelModule, SynthesizeResponseModule


class OrganizationalMapperAgent(dspy.Module):
    """
    Purpose: Multi-intent conversational agent for organizational mapping.
    
    Role: Main agent that processes user utterances through a structured pipeline:
          1. Triage: Deconstruct utterance into intents
          2. Act: Update model based on corrections
          3. Synthesize: Generate coherent response
    
    Assumptions:
    - user_utterance is the latest user message
    - chat_history is formatted conversation history
    - current_model_json is valid JSON string of organizational model
    - Returns (final_response, new_model_json) tuple
    - Maintains LLM flexibility while providing structured reasoning
    """
    
    def __init__(self):
        super().__init__()
        # Initialize the pipeline modules
        self.triage = TriageModule()
        self.extract = ExtractInfoModule()  # Mock for now
        self.update = UpdateModelModule()
        self.synthesize = SynthesizeResponseModule()
        # TODO: Add module for answering new_query (omitted for initial implementation)
    
    def forward(self, user_utterance: str, chat_history: str, 
                current_model_json: str) -> Tuple[str, str]:
        """
        Purpose: Process user utterance through multi-intent pipeline.
        
        Role: Main execution method that orchestrates Triage → Act → Synthesize.
        
        Assumptions:
        - user_utterance is non-empty user message
        - chat_history is conversation context
        - current_model_json is current state of organizational model
        - Returns (final_response, new_model_json)
        """
        
        # MOCK: Return fixed response for testing
        return "[MOCKED RESPONSE]", current_model_json
