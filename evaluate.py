#!/usr/bin/env python3
"""
Purpose: The main test harness for evaluating the DSPy application against test datasets.

Role: Core evaluation script run for every experiment to measure performance.

Assumptions:
- Test data is in JSONL format with 'input' and 'expected_output' keys
- Configuration file contains all required settings
- Results are saved to a timestamped directory for version control
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import time

import dspy
from src.main_pipeline import create_pipeline


def load_test_data(filepath: str) -> List[Dict[str, Any]]:
    """Load test data from JSONL file."""
    examples = []
    with open(filepath, 'r') as f:
        for line in f:
            examples.append(json.loads(line))
    return examples


def load_config(filepath: str) -> Dict[str, Any]:
    """Load configuration from JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)


def calculate_metrics(results: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Purpose: Calculate evaluation metrics from results.
    
    Role: Computes accuracy, latency, and other metrics for the evaluation report.
    
    Assumptions:
    - results contains 'expected' and 'actual' keys
    - Latency is measured in seconds
    """
    if not results:
        return {}
    
    # Simple exact match accuracy
    correct = sum(1 for r in results if r.get('expected') == r.get('actual'))
    accuracy = correct / len(results) if results else 0.0
    
    # Average latency
    latencies = [r.get('latency', 0) for r in results]
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
    
    return {
        "accuracy": round(accuracy, 4),
        "total_examples": len(results),
        "correct": correct,
        "avg_latency_seconds": round(avg_latency, 4)
    }


def run_evaluation(pipeline, test_data: List[Dict[str, Any]], verbose: bool = False) -> List[Dict[str, Any]]:
    """
    Purpose: Run the pipeline against all test examples and collect results.
    
    Role: Main evaluation loop that processes each test case.
    
    Assumptions:
    - pipeline is a configured MainPipeline instance
    - test_data contains 'input' and 'expected_output' keys
    """
    results = []
    
    for i, example in enumerate(test_data):
        if verbose:
            print(f"Processing example {i+1}/{len(test_data)}...")
        
        start_time = time.time()
        try:
            output = pipeline(query=example['input'])
            actual = output.get('result', '')
        except Exception as e:
            actual = f"ERROR: {str(e)}"
        
        latency = time.time() - start_time
        
        result = {
            "input": example['input'],
            "expected": example.get('expected_output', ''),
            "actual": actual,
            "latency": latency
        }
        results.append(result)
        
        if verbose:
            print(f"  Expected: {result['expected']}")
            print(f"  Actual: {result['actual']}")
            print(f"  Latency: {latency:.3f}s\n")
    
    return results


def save_results(results: List[Dict[str, Any]], metrics: Dict[str, float], output_dir: str):
    """
    Purpose: Save evaluation results and metrics to version-controlled files.
    
    Role: Persists results for reproducibility and historical tracking.
    
    Assumptions:
    - output_dir will be created if it doesn't exist
    - Results are saved as JSONL and metrics as JSON
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Save results
    results_file = output_path / 'results.jsonl'
    with open(results_file, 'w') as f:
        for result in results:
            f.write(json.dumps(result) + '\n')
    
    # Save metrics
    metrics_file = output_path / 'metrics.json'
    with open(metrics_file, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print(f"\n✓ Results saved to {output_dir}")
    print(f"  - {results_file}")
    print(f"  - {metrics_file}")


def main():
    parser = argparse.ArgumentParser(description='Evaluate DSPy application')
    parser.add_argument('--config', required=True, help='Path to config JSON file')
    parser.add_argument('--test_set', required=True, help='Path to test data JSONL file')
    parser.add_argument('--output_dir', help='Directory to save results (default: results/eval_TIMESTAMP)')
    
    args = parser.parse_args()
    
    # Load configuration
    print(f"Loading configuration from {args.config}...")
    config = load_config(args.config)
    
    # Load test data
    print(f"Loading test data from {args.test_set}...")
    test_data = load_test_data(args.test_set)
    print(f"Loaded {len(test_data)} test examples")
    
    # Create pipeline
    print("Initializing pipeline...")
    pipeline = create_pipeline(config)
    
    # Run evaluation
    print("\nRunning evaluation...")
    verbose = config.get('evaluation', {}).get('verbose', False)
    results = run_evaluation(pipeline, test_data, verbose=verbose)
    
    # Calculate metrics
    print("\nCalculating metrics...")
    metrics = calculate_metrics(results)
    
    # Print metrics
    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    for key, value in metrics.items():
        print(f"{key}: {value}")
    print("="*50)
    
    # Save results
    if args.output_dir:
        output_dir = args.output_dir
    else:
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        output_dir = f"results/eval_{timestamp}"
    
    save_results(results, metrics, output_dir)
    
    print("\n✓ Evaluation complete!")


if __name__ == '__main__':
    main()
