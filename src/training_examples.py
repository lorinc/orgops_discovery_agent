"""
Purpose: Training examples for H-001 multi-intent agent optimization.

Role: Provides gold-standard examples for DSPy optimizer (BootstrapFewShot, MIPRO).
      Examples demonstrate correct handling of multi-intent utterances.

Assumptions:
- Examples cover key scenarios: corrections, complaints, sentiment
- Used by optimizer to generate few-shot prompts
- Only need to provide inputs and final outputs (not intermediate steps)
"""

import dspy
import json


def create_training_examples():
    """
    Purpose: Create training dataset for OrganizationalMapperAgent.
    
    Role: Generates dspy.Example objects with diverse multi-intent scenarios.
    
    Assumptions:
    - Returns list of dspy.Example objects
    - Each example has inputs (user_utterance, chat_history, current_model_json)
      and outputs (final_response, new_model_json)
    - Covers frustrated corrections, neutral updates, and complex multi-intent cases
    """
    
    examples = []
    
    # ========================================================================
    # EXAMPLE 1: Frustrated correction (from guide)
    # ========================================================================
    chat_history_1 = (
        "User: Who are the teams in operations?\n"
        "Agent: The teams in operations are Engineering, Support, and Marketing."
    )
    
    current_model_1 = {
        "organization": {
            "operations": {
                "teams": ["Engineering", "Support", "Marketing"]
            }
        }
    }
    
    user_prompt_1 = (
        "This agent is shit. I have already told you, the marketing "
        "is a tool in our company, not a team, you prick!!!4"
    )
    
    gold_response_1 = (
        "I sincerely apologize for the frustration and for missing that earlier. "
        "You are right. I have now updated the model and re-classified 'marketing' "
        "as a 'tool', not a 'team'. Thank you for the correction."
    )
    
    gold_new_model_1 = {
        "organization": {
            "operations": {
                "teams": ["Engineering", "Support"],
                "tools": ["Marketing"]
            }
        }
    }
    
    example_1 = dspy.Example(
        user_utterance=user_prompt_1,
        chat_history=chat_history_1,
        current_model_json=json.dumps(current_model_1),
        final_response=gold_response_1,
        new_model_json=json.dumps(gold_new_model_1)
    ).with_inputs("user_utterance", "chat_history", "current_model_json")
    
    examples.append(example_1)
    
    # ========================================================================
    # EXAMPLE 2: Neutral correction (no frustration)
    # ========================================================================
    chat_history_2 = (
        "User: What departments do we have?\n"
        "Agent: You have Sales, Engineering, and HR departments."
    )
    
    current_model_2 = {
        "organization": {
            "departments": ["Sales", "Engineering", "HR"]
        }
    }
    
    user_prompt_2 = "Actually, we also have a Legal department."
    
    gold_response_2 = (
        "Thank you for the clarification. I've added Legal to the list of departments. "
        "Your organization now has Sales, Engineering, HR, and Legal departments."
    )
    
    gold_new_model_2 = {
        "organization": {
            "departments": ["Sales", "Engineering", "HR", "Legal"]
        }
    }
    
    example_2 = dspy.Example(
        user_utterance=user_prompt_2,
        chat_history=chat_history_2,
        current_model_json=json.dumps(current_model_2),
        final_response=gold_response_2,
        new_model_json=json.dumps(gold_new_model_2)
    ).with_inputs("user_utterance", "chat_history", "current_model_json")
    
    examples.append(example_2)
    
    # ========================================================================
    # EXAMPLE 3: Complaint about memory without correction
    # ========================================================================
    chat_history_3 = (
        "User: Our CEO is Jane Smith.\n"
        "Agent: Got it, Jane Smith is your CEO.\n"
        "User: What's the CEO's name?\n"
        "Agent: I don't have that information."
    )
    
    current_model_3 = {
        "organization": {
            "leadership": {
                "CEO": "Jane Smith"
            }
        }
    }
    
    user_prompt_3 = "I literally just told you! Why don't you remember anything?"
    
    gold_response_3 = (
        "I apologize for the confusion. You're absolutely right - you just told me "
        "that Jane Smith is your CEO. I should have remembered that. "
        "The CEO is Jane Smith, as you mentioned earlier."
    )
    
    gold_new_model_3 = current_model_3  # No change to model
    
    example_3 = dspy.Example(
        user_utterance=user_prompt_3,
        chat_history=chat_history_3,
        current_model_json=json.dumps(current_model_3),
        final_response=gold_response_3,
        new_model_json=json.dumps(gold_new_model_3)
    ).with_inputs("user_utterance", "chat_history", "current_model_json")
    
    examples.append(example_3)
    
    # ========================================================================
    # EXAMPLE 4: Pleased sentiment with new information
    # ========================================================================
    chat_history_4 = (
        "User: We have three main products.\n"
        "Agent: Great! What are they called?"
    )
    
    current_model_4 = {
        "organization": {
            "products": []
        }
    }
    
    user_prompt_4 = "They are ProductX, ProductY, and ProductZ. You're doing great!"
    
    gold_response_4 = (
        "Thank you! I've added ProductX, ProductY, and ProductZ to your product list. "
        "Your organization now has three products recorded."
    )
    
    gold_new_model_4 = {
        "organization": {
            "products": ["ProductX", "ProductY", "ProductZ"]
        }
    }
    
    example_4 = dspy.Example(
        user_utterance=user_prompt_4,
        chat_history=chat_history_4,
        current_model_json=json.dumps(current_model_4),
        final_response=gold_response_4,
        new_model_json=json.dumps(gold_new_model_4)
    ).with_inputs("user_utterance", "chat_history", "current_model_json")
    
    examples.append(example_4)
    
    # ========================================================================
    # EXAMPLE 5: Complex multi-intent (correction + complaint + sentiment)
    # ========================================================================
    chat_history_5 = (
        "User: Our main office is in New York.\n"
        "Agent: Noted. Your main office is in New York.\n"
        "User: Where is our main office?\n"
        "Agent: I believe it's in Boston."
    )
    
    current_model_5 = {
        "organization": {
            "locations": {
                "main_office": "Boston"
            }
        }
    }
    
    user_prompt_5 = (
        "No! This is ridiculous. I JUST said it's in New York, not Boston! "
        "Are you even listening to me?"
    )
    
    gold_response_5 = (
        "I sincerely apologize for that error and the frustration it caused. "
        "You're absolutely right - you clearly stated that the main office is in New York. "
        "I've corrected this in the model. The main office is now properly recorded as New York."
    )
    
    gold_new_model_5 = {
        "organization": {
            "locations": {
                "main_office": "New York"
            }
        }
    }
    
    example_5 = dspy.Example(
        user_utterance=user_prompt_5,
        chat_history=chat_history_5,
        current_model_json=json.dumps(current_model_5),
        final_response=gold_response_5,
        new_model_json=json.dumps(gold_new_model_5)
    ).with_inputs("user_utterance", "chat_history", "current_model_json")
    
    examples.append(example_5)
    
    return examples


# Create the training set
trainset = create_training_examples()
