# H-001: Multi-Intent Conversational Agent

## Overview

Implementation of a DSPy-based conversational agent that handles multi-intent user utterances through a **Triage → Act → Synthesize** pipeline.

Based on: `.external_interim_inputs/2025-11-14_Gemini_on_DSPy_intent_management.md`

## Architecture

### Three-Stage Pipeline

```
User Utterance
      ↓
[1. TRIAGE] ──→ Deconstruct into intents
      ↓           (sentiment, corrections, complaints, queries)
[2. ACT] ──────→ Update canonical model
      ↓           (apply factual corrections)
[3. SYNTHESIZE] → Generate coherent response
      ↓           (acknowledge + confirm + answer)
Final Response + Updated Model
```

## Components

### Signatures (`src/signatures/`)

1. **TriageSignature** - Analyzes utterances into component intents
2. **UpdateModelSignature** - Applies corrections to organizational model
3. **SynthesizeResponseSignature** - Generates final user-facing responses
4. **ResponseEffectiveness** - LLM-based metric for response quality

### Modules (`src/modules/`)

1. **TriageModule** - Deconstructs user input (with sentiment validation)
2. **UpdateModelModule** - Updates model (with JSON validation)
3. **SynthesizeResponseModule** - Synthesizes responses (with empathy enforcement)
4. **ResponseMetricModule** - Evaluates response quality
5. **OrganizationalMapperAgent** - Main agent orchestrating the pipeline

### Robustness Features

All modules use `dspy.Assert` for runtime validation:

- **TriageModule**: Ensures sentiment is identified
- **UpdateModelModule**: Validates JSON output, requires confirmation summary
- **SynthesizeResponseModule**: Enforces empathy when user is frustrated

## Training & Evaluation

### Training Examples (`src/training_examples.py`)

5 diverse scenarios:
1. Frustrated correction (multi-intent: sentiment + correction + complaint)
2. Neutral correction (simple factual update)
3. Complaint without correction (memory issue)
4. Pleased sentiment with new info
5. Complex multi-intent (correction + complaint + sentiment)

### Metrics (`src/metrics.py`)

**agent_metric** (strict):
- Model correctness: 100% (exact JSON match)
- Response quality: LLM-judged (0.0-1.0)
- Returns 1.0 only if both are perfect

**agent_metric_partial_credit** (alternative):
- Weighted: 60% model + 40% response
- More forgiving during optimization

### Optimization (`src/optimize_agent.py`)

Uses DSPy's `BootstrapFewShot`:
```python
optimizer = BootstrapFewShot(
    metric=agent_metric,
    max_bootstrapped_demos=2
)
compiled_agent = optimizer.compile(agent, trainset=trainset)
```

## Usage

### Basic Usage

```python
from src.modules import OrganizationalMapperAgent
import json

agent = OrganizationalMapperAgent()

response, new_model = agent(
    user_utterance="Marketing is a tool, not a team!",
    chat_history="...",
    current_model_json=json.dumps(current_model)
)
```

### With Pipeline

```python
from src.main_pipeline import create_pipeline

config = {...}  # Load from config/dev_config.json
pipeline = create_pipeline(config)

result = pipeline.forward(
    query="Marketing is a tool, not a team!",
    chat_history="...",
    model_state=current_model
)

print(result['result'])  # Final response
print(result['metadata']['new_model_state'])  # Updated model
```

### Optimization

```python
from src.optimize_agent import optimize_agent, test_compiled_agent

# Configure LLM first
import dspy
lm = dspy.OpenAI(model="gpt-3.5-turbo")
dspy.settings.configure(lm=lm)

# Optimize
compiled_agent = optimize_agent()
test_compiled_agent(compiled_agent)
```

## Example Interaction

**Input:**
```
User: "This agent is shit. I have already told you, the marketing 
       is a tool in our company, not a team, you prick!!!4"

Chat History: "User: Who are the teams in operations?
               Agent: The teams are Engineering, Support, and Marketing."

Current Model: {"operations": {"teams": ["Engineering", "Support", "Marketing"]}}
```

**Triage Output:**
- sentiment: "frustrated"
- factual_correction: "Marketing is a tool, not a team"
- contextual_complaint: "User has provided this information before"
- new_query: ""

**Update Output:**
- updated_model_json: `{"operations": {"teams": ["Engineering", "Support"], "tools": ["Marketing"]}}`
- confirmation_summary: "Changed 'marketing' type from 'team' to 'tool'"

**Synthesize Output:**
- final_response: "I sincerely apologize for the frustration and for missing that earlier. 
                   You are right. I have now updated the model and re-classified 'marketing' 
                   as a 'tool', not a 'team'. Thank you for the correction."

## Next Steps

1. Configure VertexAI/Gemini as DSPy backend
2. Test unoptimized agent
3. Run BootstrapFewShot optimization
4. Evaluate on dev_set.jsonl
5. Expand training set to 10-20 examples
6. Full evaluation on gold_set.jsonl
7. Update H-001 outcome in HYPOTHESES.md

## Key Design Decisions

- **LLM Flexibility Preserved**: No rigid if/else logic, all stages use LLM reasoning
- **Structured Reasoning**: Pipeline enforces logical flow without constraining creativity
- **Stateful Conversation**: Maintains chat_history and canonical_model across turns
- **Robust Validation**: dspy.Assert catches errors and prompts LLM to retry
- **Semantic Evaluation**: LLM-based metric judges response quality, not just exact match
- **Optimizable**: Entire pipeline can be compiled with DSPy optimizers

## References

- Guide: `.external_interim_inputs/2025-11-14_Gemini_on_DSPy_intent_management.md`
- Hypothesis: `HYPOTHESES.md` (H-001)
- Dev Standards: `.project_dev/DOC_STANDARDS.md`
- Session Log: `.project_dev/PROJECT_LOG.md`
