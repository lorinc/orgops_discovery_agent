"""
Purpose: LLM-based metric for evaluating response effectiveness.

Role: Used in the evaluation pipeline to judge if predicted responses are as good
      as gold-standard responses. Part of the metric function for optimizer.

Assumptions:
- Receives gold and predicted responses
- Returns effectiveness score between 0.0 and 1.0
- Used by my_agent_metric function in evaluation
"""

import dspy
from src.signatures import ResponseEffectiveness


class ResponseMetricModule(dspy.Module):
    """
    Purpose: Evaluates response quality using LLM-based judgment.
    
    Role: Compares predicted agent responses to gold-standard responses.
          Provides semantic evaluation beyond exact string matching.
    
    Assumptions:
    - gold and pred are dspy.Example objects with final_response fields
    - Returns float score between 0.0 (failed) and 1.0 (perfect)
    - Used during DSPy optimization to guide prompt engineering
    """
    
    def __init__(self):
        super().__init__()
        self.evaluator = dspy.ChainOfThought(ResponseEffectiveness)
    
    def forward(self, gold, pred):
        """
        Purpose: Judge the effectiveness of a predicted response.
        
        Role: Main execution method for response evaluation.
        
        Assumptions:
        - gold.final_response is the expert-written ideal response
        - pred.final_response is the agent's generated response
        - Returns float score 0.0-1.0
        """
        result = self.evaluator(
            gold_response=gold.final_response,
            predicted_response=pred.final_response
        )
        
        try:
            score = float(result.effectiveness_score)
            # Clamp score to valid range
            return max(0.0, min(1.0, score))
        except (ValueError, TypeError):
            # Failed to parse score, return 0
            return 0.0
