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
from src.modules import TriageModule, UpdateModelModule, SynthesizeResponseModule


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
        # Initialize the three-stage pipeline
        self.triage = TriageModule()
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
        
        # STAGE 1: DECONSTRUCT - Analyze utterance into component intents
        triage_result = self.triage(
            chat_history=chat_history,
            user_utterance=user_utterance
        )
        
        # STAGE 2: ACT - Update model if there's a factual correction
        if triage_result.factual_correction and \
           len(triage_result.factual_correction.strip()) > 0:
            update_result = self.update(
                current_model_json=current_model_json,
                factual_correction=triage_result.factual_correction
            )
            # Update our state
            new_model_json = update_result.updated_model_json
            confirmation = update_result.confirmation_summary
        else:
            # No correction needed
            new_model_json = current_model_json
            confirmation = ""
        
        # TODO: Process triage_result.new_query if it exists
        # For now, we'll leave new_query_answer empty
        new_query_answer = ""
        
        # STAGE 3: SYNTHESIZE - Generate final response
        synthesis_result = self.synthesize(
            sentiment=triage_result.sentiment,
            contextual_complaint=triage_result.contextual_complaint,
            confirmation_summary=confirmation,
            new_query_answer=new_query_answer
        )
        
        # Return the response AND the new state
        return synthesis_result.final_response, new_model_json
