"""
ResponseEffectiveness signature for LLM-based metric evaluation.

Per DOC_STANDARDS.md: This docstring is for humans/AI.
The Signature's docstring is functional (LLM instructions only).
"""

import dspy


class ResponseEffectiveness(dspy.Signature):
    """Judges the effectiveness of a predicted agent response against a gold-standard response.
    The prediction doesn't need to be identical, but it must achieve the same goals:
    1. Acknowledge the user's sentiment/complaint.
    2. Confirm the specific action/update.
    3. Be polite and helpful."""
    
    gold_response = dspy.InputField(desc="The ideal, expert-written response.")
    predicted_response = dspy.InputField(desc="The AI agent's generated response.")
    
    thought = dspy.OutputField(
        desc="Think step-by-step. Does the predicted response address the user's frustration? Does it confirm the same core facts as the gold response? Is it a good, empathetic, and correct response?"
    )
    effectiveness_score = dspy.OutputField(
        desc="A float score between 0.0 and 1.0. 1.0 means the predicted response is just as good as the gold one. 0.0 means it failed to meet the goals."
    )
