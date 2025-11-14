"""
Purpose: Mock extraction module that returns fixed responses.

Role: Placeholder for extraction logic. Always returns "[MOCKED RESPONSE]"
      for extracted_info and "no" for has_new_info.

Assumptions:
- This is a temporary mock for testing infrastructure
- Real implementation will extract teams, tools, processes, problems
- Used by OrganizationalMapperAgent before UpdateModelModule
"""

import dspy
from src.signatures import ExtractInfoSignature


class ExtractInfoModule(dspy.Module):
    """
    Purpose: Mock module for extracting organizational information.
    
    Role: Placeholder that returns fixed mock responses for testing.
          Does not perform actual extraction.
    
    Assumptions:
    - Returns "[MOCKED RESPONSE]" for all extracted_info
    - Returns "no" for has_new_info (no extraction performed)
    - Real implementation will use ChainOfThought(ExtractInfoSignature)
    """
    
    def __init__(self):
        super().__init__()
        # Mock: no actual DSPy program
        self.prog = None
    
    def forward(self, chat_history: str, user_utterance: str, current_model_json: str):
        """
        Purpose: Mock extraction that returns fixed response.
        
        Role: Testing placeholder - does not extract real information.
        
        Assumptions:
        - Always returns "[MOCKED RESPONSE]"
        - Always returns has_new_info="no"
        """
        # Mock response
        class MockResult:
            extracted_info = "[MOCKED RESPONSE]"
            has_new_info = "no"
        
        return MockResult()
