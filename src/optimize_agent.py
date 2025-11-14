"""
Purpose: Optimizer script for H-001 multi-intent agent.

Role: Demonstrates how to use DSPy's BootstrapFewShot optimizer to compile
      the OrganizationalMapperAgent with training examples.

Assumptions:
- Training examples are defined in src/training_examples.py
- Metric function is defined in src/metrics.py
- LLM backend is configured (VertexAI/Gemini)
- Run this after initial implementation to optimize prompts
"""

import dspy
import json
from dspy.teleprompt import BootstrapFewShot
from src.modules import OrganizationalMapperAgent
from src.training_examples import trainset
from src.metrics import agent_metric


def optimize_agent(max_bootstrapped_demos: int = 2, 
                   max_labeled_demos: int = 3):
    """
    Purpose: Compile OrganizationalMapperAgent using BootstrapFewShot.
    
    Role: Runs DSPy optimizer to generate few-shot examples and optimize prompts
          for all sub-modules (Triage, Update, Synthesize).
    
    Assumptions:
    - DSPy LLM is already configured
    - trainset contains sufficient examples (5+ recommended)
    - agent_metric is properly defined
    - Returns compiled agent ready for deployment
    """
    
    print("=" * 70)
    print("H-001: Optimizing Multi-Intent Conversational Agent")
    print("=" * 70)
    print(f"\nTraining set size: {len(trainset)} examples")
    print(f"Max bootstrapped demos: {max_bootstrapped_demos}")
    print(f"Max labeled demos: {max_labeled_demos}")
    print("\n" + "=" * 70)
    
    # 1. Instantiate the agent
    agent = OrganizationalMapperAgent()
    
    # 2. Define the optimizer
    optimizer = BootstrapFewShot(
        metric=agent_metric,
        max_bootstrapped_demos=max_bootstrapped_demos,
        max_labeled_demos=max_labeled_demos
    )
    
    # 3. Compile the agent
    print("\n🔧 Starting optimization...")
    print("This will generate few-shot examples for Triage, Update, and Synthesize modules.\n")
    
    compiled_agent = optimizer.compile(
        agent, 
        trainset=trainset
    )
    
    print("\n✅ Optimization complete!")
    print("=" * 70)
    
    return compiled_agent


def test_compiled_agent(compiled_agent):
    """
    Purpose: Quick test of compiled agent on example utterance.
    
    Role: Demonstrates compiled agent usage and validates it works.
    
    Assumptions:
    - compiled_agent is the result of optimize_agent()
    - Prints response and model update for inspection
    """
    
    print("\n" + "=" * 70)
    print("Testing Compiled Agent")
    print("=" * 70)
    
    # Test case: Frustrated correction
    chat_history = (
        "User: Who are the teams in operations?\n"
        "Agent: The teams in operations are Engineering, Support, and Marketing."
    )
    
    current_model = {
        "organization": {
            "operations": {
                "teams": ["Engineering", "Support", "Marketing"]
            }
        }
    }
    
    user_utterance = (
        "This agent is shit. I have already told you, the marketing "
        "is a tool in our company, not a team, you prick!!!4"
    )
    
    print(f"\n📝 User: {user_utterance}")
    print(f"\n📚 Current Model: {json.dumps(current_model, indent=2)}")
    
    # Run the compiled agent
    final_response, new_model_json = compiled_agent(
        user_utterance=user_utterance,
        chat_history=chat_history,
        current_model_json=json.dumps(current_model)
    )
    
    new_model = json.loads(new_model_json)
    
    print(f"\n🤖 Agent Response:\n{final_response}")
    print(f"\n📊 Updated Model: {json.dumps(new_model, indent=2)}")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    """
    Usage:
    1. Ensure .env is loaded with GCP credentials
    2. Activate venv: source venv/bin/activate
    3. Run: python src/optimize_agent.py
    """
    
    # Note: LLM should be configured before running this
    # Example:
    # import os
    # from dotenv import load_dotenv
    # load_dotenv()
    # 
    # lm = dspy.OpenAI(model="gpt-3.5-turbo", temperature=0.7, max_tokens=500)
    # dspy.settings.configure(lm=lm)
    
    print("\n⚠️  Make sure to configure DSPy LLM before running optimization!")
    print("Example:")
    print("  lm = dspy.OpenAI(model='gpt-3.5-turbo')")
    print("  dspy.settings.configure(lm=lm)")
    print("\nUncomment the configuration code in __main__ to proceed.\n")
    
    # Uncomment to run:
    # compiled_agent = optimize_agent()
    # test_compiled_agent(compiled_agent)
