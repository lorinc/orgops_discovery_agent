"""
SynthesizeResponse signature for generating final user-facing responses.

Per DOC_STANDARDS.md: This docstring is for humans/AI.
The Signature's docstring is functional (LLM instructions only).
"""

import dspy


class SynthesizeResponseSignature(dspy.Signature):
    """Generates a single, coherent, and empathetic response to the user by
    combining all processed intents."""
    
    sentiment = dspy.InputField(desc="The user's emotional state.")
    contextual_complaint = dspy.InputField(
        desc="Any complaint the user made about agent behavior."
    )
    confirmation_summary = dspy.InputField(
        desc="The summary of the update that was just performed. Empty if none."
    )
    new_query_answer = dspy.InputField(
        desc="The answer to a new question, if one was asked. Empty if none."
    )
    
    thought = dspy.OutputField(
        desc="Plan the response. 1. Acknowledge sentiment/complaint. 2. Confirm the correction. 3. Answer any new query."
    )
    final_response = dspy.OutputField(desc="The final, complete response to the user.")
