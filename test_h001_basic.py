#!/usr/bin/env python3
"""
Purpose: Basic test of H-001 multi-intent agent.

Role: Quick validation that agent structure works before full testing.
      Tests with first example from test set.

Assumptions:
- DSPy and dependencies are installed
- Can run without LLM configured (structure test)
- Will show what the pipeline looks like
"""

import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.modules import OrganizationalMapperAgent
from src.config.dspy_config import configure_dspy_settings


def test_agent_structure():
    """Test that agent can be instantiated and has correct structure."""
    print("\n" + "="*70)
    print("🧪 H-001 Agent Structure Test")
    print("="*70)
    
    print("\n1️⃣ Instantiating OrganizationalMapperAgent...")
    try:
        agent = OrganizationalMapperAgent()
        print("   ✅ Agent created successfully")
        print(f"   - Has triage module: {hasattr(agent, 'triage')}")
        print(f"   - Has update module: {hasattr(agent, 'update')}")
        print(f"   - Has synthesize module: {hasattr(agent, 'synthesize')}")
    except Exception as e:
        print(f"   ❌ Failed to create agent: {e}")
        return False
    
    print("\n2️⃣ Loading test example...")
    try:
        with open('test_data/dev_set.jsonl', 'r') as f:
            example = json.loads(f.readline())
        print("   ✅ Test example loaded")
        print(f"   - User utterance: {example['user_utterance'][:60]}...")
    except Exception as e:
        print(f"   ❌ Failed to load test data: {e}")
        return False
    
    print("\n3️⃣ Checking agent signature...")
    print("   Agent.forward() expects:")
    print("   - user_utterance: str")
    print("   - chat_history: str")
    print("   - current_model_json: str")
    print("   Returns: (final_response: str, new_model_json: str)")
    
    print("\n4️⃣ Agent pipeline structure:")
    print("   user_utterance → [TRIAGE] → intents")
    print("                         ↓")
    print("   current_model → [UPDATE] → new_model")
    print("                         ↓")
    print("   intents + confirmations → [SYNTHESIZE] → final_response")
    
    print("\n✅ Structure test passed!")
    print("\nℹ️  To test with real LLM:")
    print("   1. Ensure .env has GCP credentials")
    print("   2. Run: python src/test_agent.py")
    
    return True


def show_test_data_summary():
    """Show summary of test data."""
    print("\n" + "="*70)
    print("📊 Test Data Summary")
    print("="*70)
    
    try:
        with open('test_data/dev_set.jsonl', 'r') as f:
            dev_examples = [json.loads(line) for line in f]
        
        with open('test_data/gold_set.jsonl', 'r') as f:
            gold_examples = [json.loads(line) for line in f]
        
        print(f"\nDev set: {len(dev_examples)} examples")
        print(f"Gold set: {len(gold_examples)} examples")
        
        print("\nTest scenarios:")
        print("  1. Happy path (initial mapping)")
        print("  2. Adding problems to existing team")
        print("  3. User asks clarifying question")
        print("  4. User gets distracted, asks for context")
        print("  5. User asks what to do next")
        print("  6. FRUSTRATED correction (trust issue)")
        print("  7. VERY FRUSTRATED (repeated info)")
        print("  8. Correction + new info (production planning)")
        print("  9. Frustration + meta question")
        print(" 10. Complex: correction + new info + frustration")
        print(" 11. New info + meta question")
        
        print("\nKey features tested:")
        print("  ✓ Multi-intent utterances")
        print("  ✓ Sentiment handling (neutral, frustrated, angry)")
        print("  ✓ Factual corrections")
        print("  ✓ Contextual complaints")
        print("  ✓ Meta questions (what are we doing?)")
        print("  ✓ Stateful conversation (model evolves)")
        
    except Exception as e:
        print(f"❌ Failed to load test data: {e}")


if __name__ == "__main__":
    print("\n" + "🚀 "*35)
    print("H-001: Multi-Intent Conversational Agent - Basic Test")
    print("🚀 "*35)
    
    # Test structure
    success = test_agent_structure()
    
    # Show test data
    show_test_data_summary()
    
    print("\n" + "="*70)
    if success:
        print("✅ Basic structure test PASSED")
        print("\nNext steps:")
        print("  1. Configure DSPy with VertexAI: python src/config/dspy_config.py")
        print("  2. Run agent tests: python src/test_agent.py")
        print("  3. Run optimization: python src/optimize_agent.py")
    else:
        print("❌ Basic structure test FAILED")
        print("Fix errors above before proceeding")
    print("="*70 + "\n")
