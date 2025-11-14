"""
Purpose: Evaluation metrics for H-001 multi-intent agent.

Role: Provides metric functions for DSPy optimizer to evaluate agent performance.
      Combines strict JSON model checking with LLM-based response quality evaluation.

Assumptions:
- Used by BootstrapFewShot or other DSPy optimizers
- Receives gold and predicted dspy.Example objects
- Returns float score between 0.0 (failure) and 1.0 (perfect)
"""

import dspy
import json
from typing import Optional
from src.modules import ResponseMetricModule


# Initialize the response metric checker (singleton)
response_metric_checker = ResponseMetricModule()


def agent_metric(gold: dspy.Example, pred: dspy.Example, trace=None) -> float:
    """
    Purpose: Combined metric for OrganizationalMapperAgent evaluation.
    
    Role: Evaluates both model correctness (strict) and response quality (semantic).
          Used by DSPy optimizer to guide prompt engineering.
    
    Assumptions:
    - gold.new_model_json: Expected model state (JSON string)
    - gold.final_response: Expected response text
    - pred.new_model_json: Predicted model state (JSON string)
    - pred.final_response: Predicted response text
    - Returns 1.0 if both model and response are correct, 0.0 otherwise
    
    Note: This is a strict "all-or-nothing" metric. For partial credit,
          use weighted combination: (0.6 * model_score) + (0.4 * response_score)
    """
    
    # PART 1: Check the new_model_json (Strict JSON comparison)
    try:
        # Parse both JSON strings to dictionaries for deep comparison
        gold_model = json.loads(gold.new_model_json)
        pred_model = json.loads(pred.new_model_json)
        model_is_correct = (gold_model == pred_model)
        model_score = 1.0 if model_is_correct else 0.0
    except Exception:
        # Failed to parse JSON, it's wrong
        model_score = 0.0
    
    # PART 2: Check the final_response (Semantic LLM-based evaluation)
    # We use our LLM-based checker
    response_score = response_metric_checker(gold, pred)
    
    # PART 3: Combine Scores
    # Strict approach: Both must be perfect
    if model_score == 1.0 and response_score == 1.0:
        return 1.0
    else:
        return 0.0


def agent_metric_partial_credit(gold: dspy.Example, pred: dspy.Example, 
                                  trace=None) -> float:
    """
    Purpose: Partial credit version of agent_metric.
    
    Role: Alternative metric that gives partial credit for getting one aspect right.
          Weights model correctness higher (60%) than response quality (40%).
    
    Assumptions:
    - Same as agent_metric
    - Returns weighted average score between 0.0 and 1.0
    
    Note: May be less stable during optimization than strict all-or-nothing metric.
    """
    
    # PART 1: Check the new_model_json (Strict)
    try:
        gold_model = json.loads(gold.new_model_json)
        pred_model = json.loads(pred.new_model_json)
        model_is_correct = (gold_model == pred_model)
        model_score = 1.0 if model_is_correct else 0.0
    except Exception:
        model_score = 0.0
    
    # PART 2: Check the final_response (Semantic)
    response_score = response_metric_checker(gold, pred)
    
    # PART 3: Weighted combination (model correctness weighted higher)
    return (0.6 * model_score) + (0.4 * response_score)
