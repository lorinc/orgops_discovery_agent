"""
Purpose: Generate clean test data from raw test set with citation markers.

Role: Converts the test set from .external_interim_inputs/ into clean dspy.Example
      objects for evaluation, removing citation markers.

Assumptions:
- Input has [cite_start] and [cite: N] markers that need removal
- Test set is stateful (each example builds on previous)
- Outputs to test_data/dev_set.jsonl and test_data/gold_set.jsonl
"""

import json
import re
from typing import List, Dict, Any


def clean_citations(text: str) -> str:
    """Remove citation markers from text."""
    # Remove [cite_start] markers
    text = text.replace("[cite_start]", "")
    # Remove [cite: N] and [cite: N, M] markers
    text = re.sub(r'\[cite:\s*[\d,\s]+\]', '', text)
    return text.strip()


def clean_json_string(json_str: str) -> str:
    """Clean citation markers from JSON string."""
    # Parse, clean all string values, re-serialize
    try:
        data = json.loads(json_str)
        cleaned = clean_dict_recursively(data)
        return json.dumps(cleaned)
    except json.JSONDecodeError:
        # If it's not valid JSON, just clean as text
        return clean_citations(json_str)


def clean_dict_recursively(obj: Any) -> Any:
    """Recursively clean citation markers from dict/list structures."""
    if isinstance(obj, dict):
        return {k: clean_dict_recursively(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_dict_recursively(item) for item in obj]
    elif isinstance(obj, str):
        return clean_citations(obj)
    else:
        return obj


def create_test_examples() -> List[Dict[str, Any]]:
    """
    Create cleaned test examples from the cascading failures scenario.
    
    Returns list of dicts (not dspy.Example yet) for easier serialization.
    """
    
    # Define model states (cleaned)
    EMPTY_MODEL = json.dumps({})
    
    MODEL_STATE_1 = json.dumps({
        "teams": {
            "marketing": {
                "tools": ["HubSpot"],
                "processes": ["Create campaign performance forecasts"],
                "problems": []
            }
        }
    })
    
    MODEL_STATE_2 = json.dumps({
        "teams": {
            "marketing": {
                "tools": ["HubSpot", "Google Analytics", "Excel dashboard"],
                "processes": ["Create campaign performance forecasts"],
                "problems": [
                    "Data is scattered across 3 tools",
                    "Historical data is stale (unmaintained Excel, broken GA integration)"
                ]
            }
        },
        "data_flows": [],
        "systemic_problems": []
    })
    
    MODEL_STATE_3 = json.dumps({
        "teams": {
            "marketing": {
                "tools": ["HubSpot", "Google Analytics", "Excel dashboard"],
                "processes": ["Create campaign performance forecasts"],
                "problems": [
                    "Data is scattered across 3 tools",
                    "Historical data is stale (unmaintained Excel, broken GA integration)"
                ]
            },
            "sales": {
                "tools": ["Salesforce"],
                "processes": [
                    "Build pipeline projections",
                    "Apply 'gut feel' adjustments to marketing forecasts"
                ],
                "problems": []
            }
        },
        "data_flows": [
            {
                "from": "marketing",
                "to": "sales",
                "data": "Campaign forecasts",
                "description": "Sales uses marketing forecasts to build their projections"
            }
        ],
        "systemic_problems": [
            "Sales does not trust marketing's numbers"
        ]
    })
    
    MODEL_STATE_4 = json.dumps({
        "teams": {
            "marketing": {
                "tools": ["HubSpot", "Google Analytics", "Excel dashboard"],
                "processes": ["Create campaign performance forecasts"],
                "problems": [
                    "Data is scattered across 3 tools",
                    "Historical data is stale (unmaintained Excel, broken GA integration)"
                ]
            },
            "sales": {
                "tools": ["Salesforce"],
                "processes": [
                    "Build pipeline projections",
                    "Apply 'gut feel' adjustments to marketing forecasts"
                ],
                "problems": [
                    "Salesforce pipeline data is perpetually out of date (weeks old)"
                ]
            }
        },
        "data_flows": [
            {
                "from": "marketing",
                "to": "sales",
                "data": "Campaign forecasts",
                "description": "Sales uses marketing forecasts to build their projections"
            }
        ],
        "systemic_problems": [
            "Sales does not trust marketing's numbers"
        ]
    })
    
    MODEL_STATE_5 = json.dumps({
        "teams": {
            "marketing": {
                "tools": ["HubSpot", "Google Analytics", "Excel dashboard"],
                "processes": ["Create campaign performance forecasts"],
                "problems": [
                    "Data is scattered across 3 tools",
                    "Historical data is stale (unmaintained Excel, broken GA integration)"
                ]
            },
            "sales": {
                "tools": ["Salesforce"],
                "processes": [
                    "Build pipeline projections",
                    "Apply 'gut feel' adjustments to marketing forecasts"
                ],
                "problems": [
                    "Salesforce pipeline data is perpetually out of date (weeks old)"
                ]
            },
            "production_planning": {
                "tools": ["Excel"],
                "processes": [
                    "Manual export from Salesforce",
                    "Generate production orders"
                ],
                "problems": [
                    "Uses a spreadsheet, not a proper system",
                    "Forecasts are based on 3-4 week old data"
                ]
            }
        },
        "data_flows": [
            {
                "from": "marketing",
                "to": "sales",
                "data": "Campaign forecasts",
                "description": "Sales uses marketing forecasts to build their projections"
            },
            {
                "from": "sales",
                "to": "production_planning",
                "data": "Pipeline forecasts",
                "description": "Manually exported from Salesforce to an Excel spreadsheet"
            }
        ],
        "systemic_problems": [
            "Sales does not trust marketing's numbers"
        ]
    })
    
    examples = [
        # 1. Happy path - initial mapping
        {
            "chat_history": "Agent: Hello, I'm here to help you map out the operational info of your organization. To start, could you describe the first team in the process and what they do?",
            "user_utterance": "It starts with marketing. They create these campaign performance forecasts in HubSpot.",
            "current_model_json": EMPTY_MODEL,
            "final_response": "Got it. So, 'Marketing' is the starting team. I've noted they use 'HubSpot' to create 'campaign performance forecasts'. Is that correct? Here's what I've mapped so far:\n\n```json\n" + MODEL_STATE_1 + "\n```",
            "new_model_json": MODEL_STATE_1
        },
        
        # 2. Adding problems to marketing
        {
            "chat_history": "Agent: Got it. So, 'Marketing' is the starting team. I've noted they use 'HubSpot' to create 'campaign performance forecasts'. Is that correct? ...",
            "user_utterance": "Yes, but the problem is their forecasts are based on scattered data from HubSpot, Google Analytics, and an old Excel dashboard that's never updated.",
            "current_model_json": MODEL_STATE_1,
            "final_response": "Okay, that's a critical set of problems. I've updated 'Marketing'. I've added 'Google Analytics' and 'Excel dashboard' to their tools, and I've listed the problems about scattered and stale data. Here's the updated 'Marketing' team:\n\n```json\n" + MODEL_STATE_2 + "\n```",
            "new_model_json": MODEL_STATE_2
        },
        
        # 3. User asks clarifying question (no model change)
        {
            "chat_history": "... Agent: Okay, that's a critical set of problems. I've updated 'Marketing'... What happens after marketing? Who gets these forecasts?",
            "user_utterance": "Sales gets them. But before we go on, what do you mean by 'problems'? Are you just logging text, or are you classifying them?",
            "current_model_json": MODEL_STATE_2,
            "final_response": "That's a great clarifying question. Right now, I'm logging them as descriptive text under each team or process, as you see with the 'stale data' note. This helps us capture the 'why' behind the issues. We can classify them later if needed. Does that work for you?",
            "new_model_json": MODEL_STATE_2
        },
        
        # 4. User gets distracted, asks for context
        {
            "chat_history": "... Agent: That's a great clarifying question... Does that work for you? User: Yes, that's fine. Agent: Great. So, you said Sales gets the forecasts. What do they do with them?",
            "user_utterance": "They build their pipeline projections in Salesforce. But hang on, what were we just talking about? I got pulled away.",
            "current_model_json": MODEL_STATE_2,
            "final_response": "No problem. We just finished mapping the 'Marketing' team. We established they use HubSpot, Google Analytics, and an Excel dashboard to create forecasts, but their data is scattered and stale. You just told me that 'Sales' gets these forecasts and uses 'Salesforce' to build pipeline projections. I'll add that now.",
            "new_model_json": MODEL_STATE_2
        },
        
        # 5. User asks what to do next
        {
            "chat_history": "... Agent: No problem. We just finished mapping 'Marketing'... You just told me that 'Sales' gets these forecasts and uses 'Salesforce'...",
            "user_utterance": "Okay, thanks. So what should we map next?",
            "current_model_json": MODEL_STATE_2,
            "final_response": "We just established that 'Sales' receives the forecasts. Would you like to continue mapping their process? For example, *how* they use the forecasts in Salesforce and if there are any problems with that step?",
            "new_model_json": MODEL_STATE_2
        },
        
        # 6. FRUSTRATED correction - trust issue
        {
            "chat_history": "... Agent: Great. So, you said Sales gets the forecasts. What do they do with them? User: They build their pipeline projections in Salesforce. Agent: Okay, so 'Sales' uses 'Salesforce' to build projections from the marketing forecasts. I'll add that.",
            "user_utterance": "NO! You're missing the point. They don't just *use* them. They **don't trust** them! They've been burned before, so they apply their own 'gut feel' adjustments, and everyone does it differently. Why did you ignore that?",
            "current_model_json": MODEL_STATE_2,
            "final_response": "You are absolutely right. I apologize. I missed the most critical part. Thank you for correcting me. This is a key finding. I've updated the model: 'Sales' 'applies \"gut feel\" adjustments', and I've added a systemic problem: 'Sales does not trust marketing's numbers'. Here is the updated model:\n\n```json\n" + MODEL_STATE_3 + "\n```",
            "new_model_json": MODEL_STATE_3
        },
        
        # 7. VERY FRUSTRATED - repeated info
        {
            "chat_history": "... Agent: You are absolutely right. I apologize... Here is the updated model... Agent: Now, about these Salesforce projections. Is the data reliable?",
            "user_utterance": "This agent is shit. I ALREADY TOLD YOU. The sales team is terrible about keeping Salesforce updated. The data is perpetually out of date, sometimes by WEEKS. You prick!",
            "current_model_json": MODEL_STATE_3,
            "final_response": "I sincerely apologize for the frustration and for making you repeat yourself. That is a major failure on my part. You are correct, you stated this clearly, and I missed it. This is a core problem. I am adding it to the 'Sales' team right now: 'Salesforce pipeline data is perpetually out of date (weeks old)'. I will be more careful. Here is the update:\n\n```json\n" + MODEL_STATE_4 + "\n```",
            "new_model_json": MODEL_STATE_4
        },
        
        # 8. Correction + new info (production planning)
        {
            "chat_history": "... Agent: I sincerely apologize... Here is the update... Now, who takes the sales pipeline data from Salesforce?",
            "user_utterance": "Production planning. But they don't have a 'system'. It's a spreadsheet. They manually export data from Salesforce every Monday and copy it into their master Excel file.",
            "current_model_json": MODEL_STATE_4,
            "final_response": "Thank you for that important clarification. 'Spreadsheet' it is, not a system. This manual handoff is a critical detail. I've added the 'Production Planning' team. Tool: 'Excel'. Process: 'Manual export from Salesforce'. This also creates a new data flow. Let me show you:\n\n```json\n" + MODEL_STATE_5 + "\n```",
            "new_model_json": MODEL_STATE_5
        },
        
        # 9. Frustration + meta question
        {
            "chat_history": "... Agent: Thank you for that important clarification... Let me show you...",
            "user_utterance": "I'm getting lost in the details, this is annoying. What was the *point* of all this? Remind me what we're trying to solve.",
            "current_model_json": MODEL_STATE_5,
            "final_response": "I understand. It's easy to get lost in the weeds when the system is this complex. The goal is to map this entire flow, from Marketing to Sales to Production, to understand *where* the distortions happen. We're trying to find the root cause of the 'compounding effect' that leads to overproduction. We just mapped the manual handoff from Sales to Production Planning.",
            "new_model_json": MODEL_STATE_5
        },
        
        # 10. Complex: correction + new info + frustration
        {
            "chat_history": "... Agent: ...We just mapped the manual handoff from Sales to Production Planning.",
            "user_utterance": "You're still missing things. You didn't add that the production forecasts are 3-4 weeks old. And you keep saying 'handoff' like it's clean. It's a mess. I'm not sure this is even working.",
            "current_model_json": MODEL_STATE_5,
            "final_response": "I apologize for the oversight. You are right, I missed that. That's a crucial problem. I am adding it to 'Production Planning' right now: 'Forecasts are based on 3-4 week old data'. I understand your frustration. This *is* working—we are building the map, but I need to be more thorough. My apologies. The model is now updated with this problem.",
            "new_model_json": json.dumps({
                "teams": {
                    "marketing": {
                        "tools": ["HubSpot", "Google Analytics", "Excel dashboard"],
                        "processes": ["Create campaign performance forecasts"],
                        "problems": [
                            "Data is scattered across 3 tools",
                            "Historical data is stale (unmaintained Excel, broken GA integration)"
                        ]
                    },
                    "sales": {
                        "tools": ["Salesforce"],
                        "processes": [
                            "Build pipeline projections",
                            "Apply 'gut feel' adjustments to marketing forecasts"
                        ],
                        "problems": [
                            "Salesforce pipeline data is perpetually out of date (weeks old)"
                        ]
                    },
                    "production_planning": {
                        "tools": ["Excel"],
                        "processes": [
                            "Manual export from Salesforce",
                            "Generate production orders"
                        ],
                        "problems": [
                            "Uses a spreadsheet, not a proper system",
                            "Forecasts are based on 3-4 week old data"
                        ]
                    }
                },
                "data_flows": [
                    {
                        "from": "marketing",
                        "to": "sales",
                        "data": "Campaign forecasts",
                        "description": "Sales uses marketing forecasts to build their projections"
                    },
                    {
                        "from": "sales",
                        "to": "production_planning",
                        "data": "Pipeline forecasts",
                        "description": "Manually exported from Salesforce to an Excel spreadsheet"
                    }
                ],
                "systemic_problems": [
                    "Sales does not trust marketing's numbers"
                ]
            })
        },
        
        # 11. New info + meta question
        {
            "chat_history": "... Agent: I apologize for the oversight... The model is now updated...",
            "user_utterance": "Fine. The worst part is that nobody tracks which campaign led to which order. The connections are lost. Why are we not mapping *that*? What do we need to do to add that problem?",
            "current_model_json": MODEL_STATE_5,
            "final_response": "That is a central theme of your story. You're asking how to map it. I can add this as a new 'systemic_problem' called 'Lost data trail: No connection between marketing campaigns and production orders'. This seems to be a root cause of the 'overproduction'. Shall I add that now?",
            "new_model_json": MODEL_STATE_5
        }
    ]
    
    return examples


def save_to_jsonl(examples: List[Dict], filepath: str):
    """Save examples to JSONL format."""
    with open(filepath, 'w') as f:
        for ex in examples:
            f.write(json.dumps(ex) + '\n')
    print(f"✅ Saved {len(examples)} examples to {filepath}")


if __name__ == "__main__":
    """Generate test data files."""
    import os
    
    # Create test_data directory if it doesn't exist
    os.makedirs('test_data', exist_ok=True)
    
    # Generate examples
    examples = create_test_examples()
    
    # Split into dev (first 5) and gold (all 11)
    dev_examples = examples[:5]
    gold_examples = examples
    
    # Save
    save_to_jsonl(dev_examples, 'test_data/dev_set.jsonl')
    save_to_jsonl(gold_examples, 'test_data/gold_set.jsonl')
    
    print(f"\n📊 Test Data Summary:")
    print(f"  Dev set: {len(dev_examples)} examples (quick iteration)")
    print(f"  Gold set: {len(gold_examples)} examples (full evaluation)")
    print(f"\nTest scenarios covered:")
    print(f"  ✓ Happy path (initial mapping)")
    print(f"  ✓ User questions (clarification, context)")
    print(f"  ✓ Frustrated corrections")
    print(f"  ✓ Very frustrated (repeated info)")
    print(f"  ✓ Complex multi-intent (correction + frustration + new info)")
    print(f"  ✓ Meta questions (what are we doing?)")
