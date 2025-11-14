"""
Environment settings management.

Loads configuration from environment variables with validation.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load .env file from project root
project_root = Path(__file__).parent.parent.parent
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)


class Settings:
    """Application settings loaded from environment variables."""
    
    # GCP Configuration
    GCP_PROJECT_ID: str = os.getenv("GCP_PROJECT_ID", "")
    GCP_LOCATION: str = os.getenv("GCP_LOCATION", "us-central1")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # Credentials
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    
    # Development flags
    MOCK_LLM: bool = os.getenv("MOCK_LLM", "false").lower() == "true"
    
    @classmethod
    def validate(cls) -> None:
        """Validate required settings."""
        if not cls.GCP_PROJECT_ID:
            raise ValueError("GCP_PROJECT_ID is required")
        
        if not cls.MOCK_LLM and not cls.GOOGLE_APPLICATION_CREDENTIALS:
            raise ValueError("GOOGLE_APPLICATION_CREDENTIALS is required when MOCK_LLM=false")
        
        if cls.GOOGLE_APPLICATION_CREDENTIALS:
            creds_path = Path(cls.GOOGLE_APPLICATION_CREDENTIALS)
            if not creds_path.exists():
                raise ValueError(f"Credentials file not found: {cls.GOOGLE_APPLICATION_CREDENTIALS}")
    
    @classmethod
    def summary(cls) -> str:
        """Return a summary of current settings."""
        return f"""
Settings:
  GCP Project: {cls.GCP_PROJECT_ID}
  GCP Location: {cls.GCP_LOCATION}
  Model: {cls.GEMINI_MODEL}
  Mock LLM: {cls.MOCK_LLM}
  Credentials: {cls.GOOGLE_APPLICATION_CREDENTIALS or 'Not set'}
"""


# Validate on import
try:
    Settings.validate()
except ValueError as e:
    print(f"⚠️  Configuration warning: {e}")
    print("Set MOCK_LLM=true for development without credentials")
