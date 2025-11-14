#!/usr/bin/env python3
"""Show detailed test conversation flow."""

import json
import sys
sys.path.insert(0, '.')

from src.test_agent import load_test_examples

def show_test_details():
    """Display full conversation flow for each test."""
    examples = load_test_examples('test_data/dev_set.jsonl')
    
    for i, ex in enumerate(examples, 1):
        print("\n" + "="*80)
        print(f"TEST {i}/{len(examples)}")
        print("="*80)
        
        print("\n📜 CHAT HISTORY:")
        print("-" * 80)
        print(ex['chat_history'])
        
        print("\n\n👤 USER UTTERANCE:")
        print("-" * 80)
        print(ex['user_utterance'])
        
        print("\n\n📊 CURRENT MODEL:")
        print("-" * 80)
        model = json.loads(ex['current_model_json'])
        print(json.dumps(model, indent=2) if model else "{}")
        
        print("\n\n✅ EXPECTED RESPONSE:")
        print("-" * 80)
        print(ex['final_response'])
        
        print("\n\n✅ EXPECTED NEW MODEL:")
        print("-" * 80)
        new_model = json.loads(ex['new_model_json'])
        print(json.dumps(new_model, indent=2))
        
        print("\n" + "="*80)
        input("\nPress ENTER for next test...")

if __name__ == "__main__":
    show_test_details()
