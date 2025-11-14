"""
Triage signature for multi-intent analysis.

Per DOC_STANDARDS.md: This docstring is for humans/AI.
The Signature's docstring is functional (LLM instructions only).
"""

import dspy


class TriageSignature(dspy.Signature):
    """Analyzes a user's utterance to deconstruct it into multiple intents.
    Identifies sentiment, factual corrections, new questions, and contextual complaints."""
    
    chat_history = dspy.InputField(desc="The recent conversation history.")
    user_utterance = dspy.InputField(desc="The user's latest message.")
    
    # The "Deconstructed" parts
    sentiment = dspy.OutputField(
        desc="The user's primary emotional state. (e.g., 'frustrated', 'neutral', 'pleased')."
    )
    factual_correction = dspy.OutputField(
        desc="Any corrections to the canonical model. (e.g., 'Marketing is a tool, not a team')."
    )
    contextual_complaint = dspy.OutputField(
        desc="Any complaints about the agent's behavior or memory. (e.g., 'I already told you this')."
    )
    new_query = dspy.OutputField(
        desc="Any new, standalone questions about the model or other topics."
    )
