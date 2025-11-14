"""
Purpose: Assembles and orchestrates the complete DSPy application pipeline.

Role: Entry point for H-001 multi-intent conversational agent.
      Integrates OrganizationalMapperAgent with VertexAI/Gemini backend.

Assumptions:
- Configuration is loaded from config/*.json
- VertexAI credentials are set via GOOGLE_APPLICATION_CREDENTIALS env var
- Returns structured output compatible with evaluation harness
- Maintains conversation state (chat history and canonical model)
"""

import dspy
import json
from typing import Dict, Any, Optional
from src.modules import OrganizationalMapperAgent


class MainPipeline(dspy.Module):
    """
    Purpose: H-001 multi-intent conversational agent pipeline.
    
    Role: Wraps OrganizationalMapperAgent and manages conversation state.
          Provides interface compatible with evaluation harness.
    
    Assumptions:
    - Initialized with a valid configuration dictionary
    - Input format: {"query": str, "chat_history": str (optional), "model_state": dict (optional)}
    - Output format: {"result": str, "metadata": {"new_model_state": dict}}
    - Maintains stateful conversation through chat_history and model_state
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__()
        self.config = config
        self.agent = OrganizationalMapperAgent()
        
        # Initialize default model state
        self.default_model = {
            "organization": {
                "departments": [],
                "teams": [],
                "tools": [],
                "leadership": {},
                "locations": {},
                "products": []
            }
        }
    
    def forward(self, query: str, chat_history: Optional[str] = None, 
                model_state: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Purpose: Process user query through multi-intent agent.
        
        Role: Main execution method called by the evaluation harness.
        
        Assumptions:
        - query is the user's utterance
        - chat_history is optional conversation context (defaults to empty)
        - model_state is optional current organizational model (defaults to empty model)
        - Returns dict with 'result' (response) and 'metadata' (new model state)
        """
        # Use defaults if not provided
        if chat_history is None:
            chat_history = ""
        
        if model_state is None:
            model_state = self.default_model
        
        # Convert model state to JSON string
        current_model_json = json.dumps(model_state)
        
        # Run the agent
        final_response, new_model_json = self.agent(
            user_utterance=query,
            chat_history=chat_history,
            current_model_json=current_model_json
        )
        
        # Parse the new model state
        try:
            new_model_state = json.loads(new_model_json)
        except json.JSONDecodeError:
            # Fallback to old state if parsing fails
            new_model_state = model_state
        
        return {
            "result": final_response,
            "metadata": {
                "new_model_state": new_model_state
            }
        }


def create_pipeline(config: Dict[str, Any]) -> MainPipeline:
    """
    Purpose: Factory function to create and configure the main pipeline.
    
    Role: Used by evaluate.py and application entry points.
          Configures VertexAI/Gemini as the LLM backend.
    
    Assumptions:
    - config contains llm configuration (model, temperature, max_tokens)
    - GOOGLE_APPLICATION_CREDENTIALS env var points to service account key
    - GCP_PROJECT_ID and GCP_LOCATION are set in environment or config
    """
    from src.config.dspy_config import configure_dspy_settings
    
    # Configure DSPy with VertexAI/Gemini
    configure_dspy_settings(
        model=config.get('llm', {}).get('model'),
        temperature=config.get('llm', {}).get('temperature', 0.7),
        max_tokens=config.get('llm', {}).get('max_tokens', 1000)
    )
    
    return MainPipeline(config)
