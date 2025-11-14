"""
LLM Client for Vertex AI / Gemini.

Provides a simple interface for chat completions with streaming support.
"""

import sys
from pathlib import Path
from typing import Iterator, List, Dict, Optional
import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.config.settings import Settings


class LLMClient:
    """Client for interacting with Vertex AI Gemini models."""
    
    def __init__(self, mock: bool = False):
        """
        Initialize the LLM client.
        
        Args:
            mock: If True, use mock responses instead of real API calls
        """
        self.mock = mock or Settings.MOCK_LLM
        self.model_name = Settings.GEMINI_MODEL
        self.project_id = Settings.GCP_PROJECT_ID
        self.location = Settings.GCP_LOCATION
        
        if not self.mock:
            # Initialize Vertex AI
            vertexai.init(
                project=self.project_id,
                location=self.location
            )
            self.model = GenerativeModel(self.model_name)
            self.chat_session: Optional[ChatSession] = None
        else:
            self.model = None
            self.chat_session = None
    
    def start_chat(self, history: Optional[List[Dict[str, str]]] = None) -> None:
        """
        Start a new chat session.
        
        Args:
            history: Optional chat history in format [{"role": "user", "content": "..."}, ...]
        """
        if self.mock:
            return
        
        # Convert history to Vertex AI format if provided
        vertex_history = []
        if history:
            for msg in history:
                role = "user" if msg["role"] == "user" else "model"
                vertex_history.append({
                    "role": role,
                    "parts": [{"text": msg["content"]}]
                })
        
        self.chat_session = self.model.start_chat(history=vertex_history if vertex_history else [])
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate a response to a prompt.
        
        Args:
            prompt: The user's message
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
            
        Returns:
            The model's response as a string
        """
        if self.mock:
            return f"[MOCK] Response to: {prompt[:50]}..."
        
        if not self.chat_session:
            self.start_chat()
        
        generation_config = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }
        
        response = self.chat_session.send_message(
            prompt,
            generation_config=generation_config
        )
        
        return response.text
    
    def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> Iterator[str]:
        """
        Generate a streaming response to a prompt.
        
        Args:
            prompt: The user's message
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
            
        Yields:
            Chunks of the model's response
        """
        if self.mock:
            mock_response = f"[MOCK] Streaming response to: {prompt[:50]}..."
            for word in mock_response.split():
                yield word + " "
            return
        
        if not self.chat_session:
            self.start_chat()
        
        generation_config = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }
        
        response = self.chat_session.send_message(
            prompt,
            generation_config=generation_config,
            stream=True
        )
        
        for chunk in response:
            if chunk.text:
                yield chunk.text
    
    def reset_chat(self) -> None:
        """Reset the chat session."""
        self.chat_session = None
