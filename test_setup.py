"""
Quick test script to verify the setup.

Tests:
1. Environment variables loaded
2. Credentials file exists
3. LLM client can be initialized
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.config.settings import Settings
from src.core.llm_client import LLMClient


def test_settings():
    """Test that settings are loaded correctly."""
    print("Testing settings...")
    print(Settings.summary())
    
    assert Settings.GCP_PROJECT_ID, "GCP_PROJECT_ID not set"
    assert Settings.GCP_LOCATION, "GCP_LOCATION not set"
    assert Settings.GEMINI_MODEL, "GEMINI_MODEL not set"
    
    print("✅ Settings loaded successfully")


def test_credentials():
    """Test that credentials file exists."""
    print("\nTesting credentials...")
    
    if Settings.MOCK_LLM:
        print("⚠️  Mock mode enabled, skipping credentials check")
        return
    
    creds_path = Path(Settings.GOOGLE_APPLICATION_CREDENTIALS)
    assert creds_path.exists(), f"Credentials file not found: {creds_path}"
    
    print(f"✅ Credentials file exists: {creds_path}")


def test_llm_client():
    """Test that LLM client can be initialized."""
    print("\nTesting LLM client...")
    
    client = LLMClient()
    print(f"✅ LLM client initialized (mock={client.mock})")
    
    if client.mock:
        print("⚠️  Mock mode enabled, skipping API test")
        return
    
    print("✅ LLM client ready for API calls")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Setup Verification Test")
    print("=" * 60)
    
    try:
        test_settings()
        test_credentials()
        test_llm_client()
        
        print("\n" + "=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        print("\nYou can now run the Streamlit app:")
        print("  source venv/bin/activate && streamlit run src/ui/app.py")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ Test failed: {e}")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
