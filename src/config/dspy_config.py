"""
Purpose: DSPy LLM configuration for VertexAI/Gemini integration.

Role: Provides helper functions to configure DSPy with VertexAI backend.
      Handles environment variables and credentials.

Assumptions:
- GOOGLE_APPLICATION_CREDENTIALS env var points to service account key
- GCP_PROJECT_ID and GCP_LOCATION are set in .env
- GEMINI_MODEL specifies which Gemini model to use
"""

import os
import dspy
from typing import Optional
from dotenv import load_dotenv


def configure_vertexai_lm(
    project_id: Optional[str] = None,
    location: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 1000
) -> dspy.LM:
    """
    Configure DSPy with VertexAI/Gemini backend.
    
    Args:
        project_id: GCP project ID (defaults to env var)
        location: GCP location (defaults to env var)
        model: Gemini model name (defaults to env var)
        temperature: LLM temperature
        max_tokens: Max output tokens
    
    Returns:
        Configured DSPy LM instance
    """
    # Load environment variables
    load_dotenv()
    
    # Get configuration from env vars if not provided
    project_id = project_id or os.getenv('GCP_PROJECT_ID')
    location = location or os.getenv('GCP_LOCATION', 'us-central1')
    model = model or os.getenv('GEMINI_MODEL', 'gemini-2.0-flash-exp')
    
    # Check credentials
    credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    if not credentials_path or not os.path.exists(credentials_path):
        raise ValueError(
            f"GOOGLE_APPLICATION_CREDENTIALS not set or file not found: {credentials_path}\n"
            "Please set this environment variable to point to your service account key."
        )
    
    if not project_id:
        raise ValueError(
            "GCP_PROJECT_ID not set. Please set this in your .env file or pass as argument."
        )
    
    print(f"🔧 Configuring DSPy with VertexAI:")
    print(f"   Project: {project_id}")
    print(f"   Location: {location}")
    print(f"   Model: {model}")
    print(f"   Temperature: {temperature}")
    print(f"   Max tokens: {max_tokens}")
    
    # DSPy 3.x uses LiteLLM format: "vertex_ai/model-name"
    # Load credentials from service account key file
    try:
        import json
        
        # Read credentials from file
        with open(credentials_path, 'r') as f:
            vertex_credentials_json = json.load(f)
        
        # Format model for LiteLLM VertexAI provider
        litellm_model = f"vertex_ai/{model}"
        
        lm = dspy.LM(
            model=litellm_model,
            temperature=temperature,
            max_tokens=max_tokens,
            vertex_credentials=vertex_credentials_json
        )
        
        print("✅ VertexAI LM configured successfully")
        return lm
        
    except Exception as e:
        print(f"❌ Failed to configure VertexAI LM: {e}")
        print(f"   Error details: {type(e).__name__}: {str(e)}")
        raise ValueError(
            f"Failed to configure VertexAI. Please check:\n"
            f"  1. Service account credentials are valid\n"
            f"  2. Project ID is correct: {project_id}\n"
            f"  3. Model is available: {model}\n"
            f"  4. VertexAI API is enabled in GCP project\n"
            f"  5. google-cloud-aiplatform is installed"
        )


def configure_dspy_settings(
    lm: Optional[dspy.LM] = None,
    **lm_kwargs
) -> None:
    """
    Configure global DSPy settings.
    
    Args:
        lm: Pre-configured LM instance, or None to create one
        **lm_kwargs: Arguments to pass to configure_vertexai_lm if lm is None
    """
    if lm is None:
        lm = configure_vertexai_lm(**lm_kwargs)
    
    if lm is not None:
        dspy.settings.configure(lm=lm)
        print("✅ DSPy settings configured")
    else:
        print("⚠️  DSPy settings NOT configured (using mock)")


def get_mock_lm():
    """
    Get a mock LM for testing without API calls.
    
    WARNING: This is for structure testing only. It will not produce
    meaningful outputs.
    """
    print("⚠️  Using MOCK LM - no real API calls will be made")
    
    # For testing, we can use a simple wrapper
    # In practice, you'd want to use dspy.DummyLM or similar
    class MockLM:
        def __call__(self, prompt, **kwargs):
            return "Mock response"
    
    return MockLM()


if __name__ == "__main__":
    """Test configuration."""
    print("\n" + "="*70)
    print("Testing DSPy VertexAI Configuration")
    print("="*70 + "\n")
    
    try:
        configure_dspy_settings()
        print("\n✅ Configuration test passed")
    except Exception as e:
        print(f"\n❌ Configuration test failed: {e}")
