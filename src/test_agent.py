"""
Purpose: Test runner for H-001 multi-intent agent.

Role: Loads test data, runs agent on examples, displays results.
      Provides quick validation before full optimization.

Assumptions:
- Test data exists in test_data/dev_set.jsonl or test_data/gold_set.jsonl
- DSPy LLM is configured
- Agent is instantiated and ready to use
"""

import json
import dspy
from typing import List, Dict, Any
from src.modules import OrganizationalMapperAgent
from src.main_pipeline import MainPipeline


def load_test_examples(filepath: str) -> List[Dict[str, Any]]:
    """Load test examples from JSONL file."""
    examples = []
    with open(filepath, 'r') as f:
        for line in f:
            examples.append(json.loads(line))
    return examples


def run_agent_on_example(agent: OrganizationalMapperAgent, 
                         example: Dict[str, Any],
                         verbose: bool = True) -> Dict[str, Any]:
    """
    Run agent on a single test example.
    
    Returns dict with:
    - predicted_response: str
    - predicted_model: str (JSON)
    - gold_response: str
    - gold_model: str (JSON)
    - match: bool (whether prediction matches gold)
    """
    # Extract inputs
    user_utterance = example['user_utterance']
    chat_history = example['chat_history']
    current_model_json = example['current_model_json']
    
    # Extract gold outputs
    gold_response = example['final_response']
    gold_model = example['new_model_json']
    
    if verbose:
        print("\n" + "="*70)
        print(f"📝 User: {user_utterance[:100]}...")
        print("="*70)
    
    try:
        # Run the agent
        predicted_response, predicted_model = agent(
            user_utterance=user_utterance,
            chat_history=chat_history,
            current_model_json=current_model_json
        )
        
        # Check if model matches
        try:
            gold_dict = json.loads(gold_model)
            pred_dict = json.loads(predicted_model)
            model_match = (gold_dict == pred_dict)
        except json.JSONDecodeError:
            model_match = False
        
        if verbose:
            print(f"\n🤖 Agent Response:\n{predicted_response[:200]}...")
            print(f"\n📊 Model Match: {'✅ YES' if model_match else '❌ NO'}")
            if not model_match:
                print(f"\n  Expected keys: {list(gold_dict.keys()) if 'gold_dict' in locals() else 'N/A'}")
                print(f"  Got keys: {list(pred_dict.keys()) if 'pred_dict' in locals() else 'N/A'}")
        
        return {
            'predicted_response': predicted_response,
            'predicted_model': predicted_model,
            'gold_response': gold_response,
            'gold_model': gold_model,
            'model_match': model_match,
            'error': None
        }
        
    except Exception as e:
        if verbose:
            print(f"\n❌ ERROR: {str(e)}")
        return {
            'predicted_response': None,
            'predicted_model': None,
            'gold_response': gold_response,
            'gold_model': gold_model,
            'model_match': False,
            'error': str(e)
        }


def test_agent(test_file: str = 'test_data/dev_set.jsonl', 
               verbose: bool = True,
               stop_on_error: bool = False):
    """
    Test agent on a test set.
    
    Args:
        test_file: Path to JSONL test file
        verbose: Print detailed output
        stop_on_error: Stop on first error
    """
    print("\n" + "="*70)
    print(f"🧪 Testing H-001 Multi-Intent Agent")
    print("="*70)
    print(f"Test file: {test_file}")
    
    # Load examples
    examples = load_test_examples(test_file)
    print(f"Loaded {len(examples)} test examples")
    
    # Initialize agent
    print("\n🔧 Initializing agent...")
    agent = OrganizationalMapperAgent()
    
    # Run tests
    results = []
    for i, example in enumerate(examples, 1):
        print(f"\n{'='*70}")
        print(f"Test {i}/{len(examples)}")
        print(f"{'='*70}")
        
        result = run_agent_on_example(agent, example, verbose=verbose)
        results.append(result)
        
        if result['error'] and stop_on_error:
            print(f"\n❌ Stopping on error: {result['error']}")
            break
    
    # Summary
    print("\n" + "="*70)
    print("📊 Test Summary")
    print("="*70)
    
    total = len(results)
    errors = sum(1 for r in results if r['error'])
    model_matches = sum(1 for r in results if r['model_match'])
    
    print(f"Total tests: {total}")
    print(f"Errors: {errors}")
    print(f"Model matches: {model_matches}/{total - errors} ({100*model_matches/(total-errors) if total > errors else 0:.1f}%)")
    
    return results


def test_single_example(example_dict: Dict[str, Any]):
    """Test agent on a single example (for debugging)."""
    agent = OrganizationalMapperAgent()
    result = run_agent_on_example(agent, example_dict, verbose=True)
    return result


if __name__ == "__main__":
    """
    Usage:
    1. Configure DSPy LLM first
    2. Run: python src/test_agent.py
    
    For quick test:
    python src/test_agent.py  # Uses dev_set.jsonl (5 examples)
    
    For full test:
    # Edit this file to use 'test_data/gold_set.jsonl'
    """
    
    import os
    from dotenv import load_dotenv
    from src.config.dspy_config import configure_dspy_settings
    
    # Load environment variables
    load_dotenv()
    
    # Configure DSPy with VertexAI/Gemini
    print("\n🔧 Configuring DSPy with VertexAI/Gemini...")
    try:
        configure_dspy_settings()
        print("✅ DSPy configured successfully\n")
        
        # Run tests on dev set
        test_agent('test_data/dev_set.jsonl', verbose=True, stop_on_error=False)
        
    except Exception as e:
        print(f"\n❌ Configuration failed: {e}")
        print("\nPlease check:")
        print("  1. GOOGLE_APPLICATION_CREDENTIALS is set and file exists")
        print("  2. GCP_PROJECT_ID is set in .env")
        print("  3. Service account has VertexAI permissions")
