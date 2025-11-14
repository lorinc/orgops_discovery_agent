# H-001 Architecture Diagram

## Pipeline Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    OrganizationalMapperAgent                     │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ INPUTS                                                      │ │
│  │ • user_utterance: str                                       │ │
│  │ • chat_history: str                                         │ │
│  │ • current_model_json: str                                   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ STAGE 1: TRIAGE (TriageModule)                             │ │
│  │ ┌────────────────────────────────────────────────────────┐ │ │
│  │ │ TriageSignature (ChainOfThought)                       │ │ │
│  │ │ • Analyzes user utterance                              │ │ │
│  │ │ • Deconstructs into component intents                  │ │ │
│  │ └────────────────────────────────────────────────────────┘ │ │
│  │                                                              │ │
│  │ OUTPUTS:                                                     │ │
│  │ • sentiment: str (frustrated/neutral/pleased)               │ │
│  │ • factual_correction: str                                   │ │
│  │ • contextual_complaint: str                                 │ │
│  │ • new_query: str                                            │ │
│  │                                                              │ │
│  │ ASSERTIONS:                                                  │ │
│  │ ✓ sentiment must be non-empty                               │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ STAGE 2: ACT (UpdateModelModule)                           │ │
│  │ ┌────────────────────────────────────────────────────────┐ │ │
│  │ │ UpdateModelSignature (ChainOfThought)                  │ │ │
│  │ │ • Applies factual correction to model                  │ │ │
│  │ │ • Generates updated JSON                               │ │ │
│  │ └────────────────────────────────────────────────────────┘ │ │
│  │                                                              │ │
│  │ CONDITIONAL: Only if factual_correction exists              │ │
│  │                                                              │ │
│  │ OUTPUTS:                                                     │ │
│  │ • updated_model_json: str                                   │ │
│  │ • confirmation_summary: str                                 │ │
│  │                                                              │ │
│  │ ASSERTIONS:                                                  │ │
│  │ ✓ updated_model_json must be valid JSON                     │ │
│  │ ✓ confirmation_summary must be non-empty                    │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ STAGE 3: SYNTHESIZE (SynthesizeResponseModule)             │ │
│  │ ┌────────────────────────────────────────────────────────┐ │ │
│  │ │ SynthesizeResponseSignature (ChainOfThought)           │ │ │
│  │ │ • Combines all processed intents                       │ │ │
│  │ │ • Generates coherent, empathetic response              │ │ │
│  │ └────────────────────────────────────────────────────────┘ │ │
│  │                                                              │ │
│  │ INPUTS:                                                      │ │
│  │ • sentiment (from Triage)                                   │ │
│  │ • contextual_complaint (from Triage)                        │ │
│  │ • confirmation_summary (from Update)                        │ │
│  │ • new_query_answer (TODO: future module)                    │ │
│  │                                                              │ │
│  │ OUTPUTS:                                                     │ │
│  │ • final_response: str                                       │ │
│  │                                                              │ │
│  │ ASSERTIONS:                                                  │ │
│  │ ✓ final_response must be non-empty                          │ │
│  │ ✓ If frustrated → must contain empathy words                │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ OUTPUTS                                                     │ │
│  │ • final_response: str                                       │ │
│  │ • new_model_json: str                                       │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Evaluation Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                         agent_metric                             │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PART 1: Model Correctness (Strict)                         │ │
│  │ • Parse gold.new_model_json                                 │ │
│  │ • Parse pred.new_model_json                                 │ │
│  │ • Deep comparison (dict equality)                           │ │
│  │ • model_score = 1.0 if equal, else 0.0                      │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PART 2: Response Quality (LLM-based)                       │ │
│  │ ┌────────────────────────────────────────────────────────┐ │ │
│  │ │ ResponseMetricModule                                   │ │ │
│  │ │ ┌──────────────────────────────────────────────────┐   │ │ │
│  │ │ │ ResponseEffectiveness (ChainOfThought)           │   │ │ │
│  │ │ │ • Compares gold vs predicted response            │   │ │ │
│  │ │ │ • Judges semantic quality (0.0-1.0)              │   │ │ │
│  │ │ └──────────────────────────────────────────────────┘   │ │ │
│  │ └────────────────────────────────────────────────────────┘ │ │
│  │ • response_score = float(effectiveness_score)               │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PART 3: Combine Scores                                     │ │
│  │ • Strict: return 1.0 if both perfect, else 0.0              │ │
│  │ • Partial: return 0.6*model + 0.4*response                  │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Optimization Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                      BootstrapFewShot                            │
│                                                                   │
│  INPUT: trainset (5 examples)                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Example 1: Frustrated correction                            │ │
│  │ Example 2: Neutral correction                               │ │
│  │ Example 3: Complaint without correction                     │ │
│  │ Example 4: Pleased sentiment                                │ │
│  │ Example 5: Complex multi-intent                             │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ For each example:                                           │ │
│  │ 1. Run OrganizationalMapperAgent                            │ │
│  │ 2. Get prediction                                           │ │
│  │ 3. Call agent_metric(gold, pred)                            │ │
│  │ 4. If score < 1.0, learn from mistake                       │ │
│  │ 5. Generate better few-shot examples                        │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ Optimize prompts for ALL modules:                           │ │
│  │ • TriageModule → Better intent extraction                   │ │
│  │ • UpdateModelModule → Better model updates                  │ │
│  │ • SynthesizeResponseModule → Better responses               │ │
│  └────────────────────────────────────────────────────────────┘ │
│                              ↓                                    │
│  OUTPUT: compiled_agent (with optimized prompts)                 │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Example

```
INPUT:
┌─────────────────────────────────────────────────────────────────┐
│ user_utterance: "This is shit! Marketing is a tool, not a team!"│
│ chat_history: "User: What teams? Agent: Eng, Support, Marketing"│
│ current_model: {"teams": ["Eng", "Support", "Marketing"]}       │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                        [TRIAGE]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ sentiment: "frustrated"                                          │
│ factual_correction: "Marketing is a tool, not a team"           │
│ contextual_complaint: ""                                         │
│ new_query: ""                                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                        [UPDATE]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ updated_model: {"teams": ["Eng", "Support"],                    │
│                 "tools": ["Marketing"]}                          │
│ confirmation: "Moved Marketing from teams to tools"             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                      [SYNTHESIZE]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ final_response: "I apologize for the frustration. You're right. │
│                  I've updated the model - Marketing is now       │
│                  classified as a tool, not a team."              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
OUTPUT:
┌─────────────────────────────────────────────────────────────────┐
│ final_response: "I apologize..."                                │
│ new_model_json: '{"teams": ["Eng", "Support"],                  │
│                   "tools": ["Marketing"]}'                       │
└─────────────────────────────────────────────────────────────────┘
```

## Module Dependencies

```
OrganizationalMapperAgent
├── TriageModule
│   └── TriageSignature
├── UpdateModelModule
│   └── UpdateModelSignature
└── SynthesizeResponseModule
    └── SynthesizeResponseSignature

ResponseMetricModule (for evaluation)
└── ResponseEffectiveness

agent_metric
└── ResponseMetricModule
```

## Key Design Principles

1. **Separation of Concerns**: Each stage has one job
2. **LLM Flexibility**: No rigid logic, all reasoning via prompts
3. **Structured Flow**: Pipeline enforces logical progression
4. **Runtime Validation**: dspy.Assert catches errors early
5. **Semantic Evaluation**: LLM judges quality, not just exact match
6. **Optimizable**: All prompts can be improved via BootstrapFewShot
